Обменивайте токен, отправленный клиентом шлюзу, на токен доступа Google Cloud через Google Security Token Service (STS), чтобы API Google Cloud авторизовывали каждый запрос от имени конечного пользователя.

## Об обмене {#about}

{{< reuse "agw-docs/snippets/te-google-about.md" >}}

### Настройки Google STS {#settings}

Google STS использует стандартное разрешение RFC 8693 и настраивается общим методом `oauthTokenExchange`. Следующие настройки специфичны для Google.

| Поле | Значение для Google |
| -- | -- |
| `host`, `path` | `sts.googleapis.com:443` и `/v1/token`. |
| `policies.backendTLS` | `{}`. Порт `443` в `host` сам по себе не включает TLS, поэтому задайте `backendTLS` для TLS-соединения с STS. |
| `grantType` | `tokenExchange`, значение по умолчанию. |
| `subjectToken.tokenType` | `urn:ietf:params:oauth:token-type:jwt` или `urn:ietf:params:oauth:token-type:id_token` для провайдера OIDC. Google не принимает для него значение по умолчанию `urn:ietf:params:oauth:token-type:access_token`. |
| `requestedTokenType` | `urn:ietf:params:oauth:token-type:access_token`. Обязательно для Google. |
| `audiences` | Полное имя ресурса провайдера пула удостоверений рабочих нагрузок в формате `//iam.googleapis.com/projects/PROJECT_NUMBER/locations/global/workloadIdentityPools/POOL_ID/providers/PROVIDER_ID`. Обратите внимание на начальные `//` и номер проекта. |
| `scopes` | Обязательно для Google. Используйте `https://www.googleapis.com/auth/cloud-platform` или более узкую область OAuth для вызываемого API. |
| `clientAuth` | Не задавайте. STS не аутентифицирует клиент. |

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Установите [Docker](https://docs.docker.com/get-started/get-docker/) для запуска демонстрационного провайдера удостоверений.
3. Установите [CLI `gcloud`](https://docs.cloud.google.com/sdk/docs/install-sdk) и войдите в проект Google Cloud, где можете создавать пулы удостоверений рабочих нагрузок и бакеты Cloud Storage, например с ролями `roles/iam.workloadIdentityPoolAdmin` и `roles/storage.admin`.
4. Установите [`jq`](https://jqlang.org/download/).

## Шаг 1: Запуск демонстрационного провайдера удостоверений {#idp}

Запустите Keycloak как провайдер удостоверений, выдающий входящий токен. В области примера есть конфиденциальный клиент `agent`, добавляющий аудиторию `agentgateway` к токенам, и пользователь `testuser` с паролем `testpass`.

Google требует URL издателя с `https://`. В примере Keycloak работает по обычному HTTP на вашей машине, поэтому переменная `KC_HOSTNAME` фиксирует издателя как `https://keycloak.example.com`. Google не обращается к этому хосту: вместо этого вы загружаете в Google ключи подписи области. В промышленной среде используйте собственный IdP с настоящим URL издателя.

1. Сохраните определение области в файл.

   ```sh
   cat > agentgateway-realm.json <<'EOF'
   {
     "realm": "agentgateway",
     "enabled": true,
     "clients": [
       {
         "clientId": "agent",
         "secret": "agent-secret",
         "publicClient": false,
         "standardFlowEnabled": false,
         "directAccessGrantsEnabled": true,
         "protocolMappers": [
           {
             "name": "google-audience",
             "protocol": "openid-connect",
             "protocolMapper": "oidc-audience-mapper",
             "config": {
               "included.custom.audience": "agentgateway",
               "access.token.claim": "true"
             }
           }
         ]
       }
     ],
     "users": [
       {
         "username": "testuser",
         "enabled": true,
         "email": "testuser@example.com",
         "emailVerified": true,
         "firstName": "Test",
         "lastName": "User",
         "credentials": [{"type": "password", "value": "testpass", "temporary": false}]
       }
     ]
   }
   EOF
   ```

2. Запустите Keycloak с областью на порту `7080`.

   ```sh
   docker run -d --name keycloak -p 7080:8080 \
     -v "$PWD/agentgateway-realm.json:/opt/keycloak/data/import/agentgateway-realm.json:ro" \
     -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
     -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
     -e KC_HOSTNAME=https://keycloak.example.com \
     quay.io/keycloak/keycloak:{{< reuse "agw-docs/versions/keycloak.md" >}} \
     start-dev --import-realm --http-port=8080
   ```

3. Дождитесь доступности области.

   ```sh
   until curl -sf http://localhost:7080/realms/agentgateway/.well-known/openid-configuration > /dev/null; do sleep 2; done
   ```

4. Получите токен для `testuser` и сохраните в переменную окружения. Токены Keycloak истекают через 5 минут, поэтому при возвращении к руководству позже получите новый.

   ```sh
   export INBOUND_TOKEN=$(curl -s http://localhost:7080/realms/agentgateway/protocol/openid-connect/token \
     -u agent:agent-secret -d grant_type=password \
     -d username=testuser -d password=testpass | jq -r .access_token)
   ```

5. Декодируйте полезную нагрузку токена и сохраните утверждение `sub`. Google использует его для идентификации федеративного пользователя.

   ```sh
   echo "$INBOUND_TOKEN" | cut -d. -f2 | jq -R 'gsub("-";"+") | gsub("_";"/") | . + ("=" * ((4 - (length % 4)) % 4)) | @base64d | fromjson | {iss, aud, sub}'
   export USER_SUB=$(echo "$INBOUND_TOKEN" | cut -d. -f2 | jq -rR 'gsub("-";"+") | gsub("_";"/") | . + ("=" * ((4 - (length % 4)) % 4)) | @base64d | fromjson | .sub')
   ```

   Пример вывода:

   ```json
   {
     "iss": "https://keycloak.example.com/realms/agentgateway",
     "aud": "agentgateway",
     "sub": "c4bfb640-7fa6-4dcc-a742-190df95dc030"
   }
   ```

6. Сохраните ключи подписи области в файл для загрузки в Google на следующем шаге. Фильтр `jq` оставляет ключи подписи и исключает ключ шифрования.

   ```sh
   curl -s http://localhost:7080/realms/agentgateway/protocol/openid-connect/certs \
     | jq '{keys: [.keys[] | select(.use == "sig")]}' > jwks.json
   ```

   В примере Keycloak хранит ключи в памяти. После перезапуска контейнера он создаёт новые ключи, и нужно загрузить провайдеру новый файл `jwks.json` командой `gcloud iam workload-identity-pools providers update-oidc`.

## Шаг 2: Настройка Workload Identity Federation {#wif}

{{< reuse "agw-docs/snippets/te-google-wif-setup.md" >}}

## Шаг 3: Настройка обмена токенами {#token-exchange}

1. Создайте файл конфигурации. Маршрут направляет запросы в API Cloud Storage, а политика `oauthTokenExchange` на бэкенде сначала обменивает входящий токен в Google STS. Оболочка подставляет номер проекта, идентификатор пула и идентификатор провайдера.

   ```sh
   cat > config.yaml <<EOF
   # yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
   routes:
   - name: google-storage
     backends:
     - host: storage.googleapis.com:443
       policies:
         backendTLS: {}
         backendAuth:
           oauthTokenExchange:
             host: sts.googleapis.com:443
             path: /v1/token
             policies:
               backendTLS: {}
             subjectToken:
               tokenType: urn:ietf:params:oauth:token-type:jwt
             requestedTokenType: urn:ietf:params:oauth:token-type:access_token
             audiences:
             - //iam.googleapis.com/projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/$POOL_ID/providers/$PROVIDER_ID
             scopes:
             - https://www.googleapis.com/auth/cloud-platform
   EOF
   ```

   Описание настроек см. в разделе [Настройки Google STS](#settings).

2. Во втором терминале перейдите в каталог с файлом `config.yaml` и запустите agentgateway с конфигурацией. Первый терминал оставьте для команд `curl`, чтобы в нём сохранились переменные `INBOUND_TOKEN`, `USER_SUB` и `BUCKET`.

   ```sh
   agentgateway -f config.yaml
   ```

## Шаг 4: Проверка обмена {#verify}

1. В первом терминале получите новый токен для `testuser`. Токен из шага 1, скорее всего, уже истёк: срок действия токенов Keycloak — 5 минут. Утверждение `sub` нового токена такое же, поэтому привязка IAM из шага 2 по-прежнему действует.

   ```sh
   export INBOUND_TOKEN=$(curl -s http://localhost:7080/realms/agentgateway/protocol/openid-connect/token \
     -u agent:agent-secret -d grant_type=password \
     -d username=testuser -d password=testpass | jq -r .access_token)
   ```

2. Запросите список объектов бакета через шлюз с токеном Keycloak. Шлюз обменяет его в Google STS и передаст запрос в Cloud Storage с токеном доступа Google.

   ```sh
   curl -s http://localhost:3000/storage/v1/b/$BUCKET/o \
     -H "authorization: Bearer $INBOUND_TOKEN"
   ```

   Cloud Storage авторизует запрос как федеративное удостоверение `testuser` и вернёт объекты бакета.

   ```json
   {
     "kind": "storage#objects",
     "items": [
       {
         "kind": "storage#object",
         "name": "hello.txt",
         "bucket": "agentgateway-te-my-project",
         ...
       }
     ]
   }
   ```

3. Отправьте запрос без токена. Шлюзу нечего обменивать, поэтому он отклонит запрос с ответом `400`, не обращаясь к STS.

   ```sh
   curl -s -w " %{http_code}\n" http://localhost:3000/storage/v1/b/$BUCKET/o
   ```

   Пример вывода:

   ```
   invalid request 400
   ```

Сам обмен не проверяет входящий токен — это делает Google. Чтобы отклонять недействительные или истёкшие токены в шлюзе до обращения к STS, добавьте на маршрут политику {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}}. Задайте в ней `preserveToken: true`, чтобы токен оставался в запросе к моменту обмена.

## Устранение неполадок {#troubleshooting}

При ошибке обмена шлюз возвращает `400` с телом `invalid request`. Ответ STS записывается на уровне debug. Чтобы его увидеть, запустите agentgateway с переменной окружения `RUST_LOG=info,agentgateway::http::auth::oauth=debug` и найдите `oauth token exchange rejected by authorization server` в выводе.

| Ошибка | Причина |
| -- | -- |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
| `502` с `backend authentication failed` или `503` с `connection reset` | Шлюз подключается к STS (`502`) или Cloud Storage (`503`) по обычному HTTP, и сервер сбрасывает соединение. В журналах шлюза видно `Connection reset by peer`. Задайте `policies.backendTLS: {}` и для метода `oauthTokenExchange`, и для бэкенда. |{{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
| `502` с `Connection reset by peer` | Шлюз подключается к STS или Cloud Storage по обычному HTTP. Задайте `policies.backendTLS: {}` и для метода `oauthTokenExchange`, и для бэкенда. |{{< /version >}}
| `invalid_request`: Invalid value for "audience". | Значение `audiences` не является полным именем ресурса провайдера. Оно должно начинаться с `//iam.googleapis.com/projects/`, а не `https://`. |
| `invalid_target`: The target service indicated by the "audience" parameters is invalid. | Значение `audiences` указывает на несуществующего или отключённого провайдера. Проверьте номер проекта, идентификатор пула и идентификатор провайдера. |
| `invalid_request`: Invalid value of requested_token_type in request. | Задайте для `requestedTokenType` значение `urn:ietf:params:oauth:token-type:access_token`. |
| `invalid_request`: Scope(s) must be provided. | Задайте хотя бы одно значение в `scopes`. |
| `invalid_grant` | Google отклонил входящий токен. Проверьте совпадение `iss` токена с URI издателя провайдера, наличие `aud` среди разрешённых аудиторий, срок действия токена и актуальность загруженных ключей. |

Если обмен успешен, но Cloud Storage возвращает `403`, у федеративного удостоверения нет доступа к бакету. Проверьте номер проекта и утверждение `sub` токена в привязке IAM и подождите несколько минут, пока изменения IAM вступят в силу.

## Очистка {#cleanup}

1. Остановите agentgateway сочетанием `Ctrl+C` в его терминале и удалите контейнер Keycloak.

   ```sh
   docker rm -f keycloak
   ```

2. Удалите ресурсы Google Cloud.

   ```sh
   gcloud storage rm --recursive gs://$BUCKET
   gcloud iam workload-identity-pools delete $POOL_ID --project $PROJECT_ID --location global --quiet
   ```

   Удалённый пул 30 дней остаётся в состоянии мягкого удаления; в этот период его идентификатор нельзя использовать повторно. Для повторного использования восстановите пул командой `gcloud iam workload-identity-pools undelete`.
