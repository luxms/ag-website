Обменивайте пользовательский токен доступа Keycloak, отправленный клиентом шлюзу, на новый токен Keycloak, чтобы бэкенд получал токен для собственной аудитории.

## Об обмене {#about}

{{< reuse "agw-docs/snippets/te-keycloak-about.md" >}}

### Настройки Keycloak {#settings}

Keycloak использует стандартное разрешение RFC 8693 и настраивается общим методом `oauthTokenExchange`. Следующие настройки специфичны для Keycloak.

| Поле | Значение для Keycloak |
| -- | -- |
| `host`, `path` | Хост и порт Keycloak и `/realms/REALM/protocol/openid-connect/token`. Keycloak сверяет утверждение `iss` входящего токена с этим URL, поэтому шлюз должен обращаться к Keycloak по тому же имени хоста, которое выдало токен. |
| `policies.backendTLS` | `{}`, если Keycloak работает по HTTPS. Порт `443` в `host` сам по себе не включает TLS. |
| `grantType` | `tokenExchange`, значение по умолчанию. |
| `subjectToken.tokenType` | `urn:ietf:params:oauth:token-type:access_token`, значение по умолчанию. Keycloak принимает в качестве токена субъекта только токены доступа. |
| `requestedTokenType` | Опустите или задайте `urn:ietf:params:oauth:token-type:access_token`. Keycloak также выдаёт ID-токены, но отклоняет тип JWT. |
| `audiences` | Идентификаторы клиентов бэкендов, для которых выдаётся токен, например `backend`. Каждая аудитория должна быть доступна клиенту шлюза. Если поле не задано, токен получает все доступные клиенту шлюза аудитории. |
| `scopes` | Необязательно. Области клиента шлюза, назначенные по умолчанию или необязательные. |
| `clientAuth` | Обязательно. Идентификатор и секрет конфиденциального клиента шлюза. Задайте `method` как `clientSecretBasic` (по умолчанию) или `clientSecretPost`. |

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Получите административный доступ к Keycloak 26.2 или новее. Для локального выполнения руководства запустите Keycloak в режиме разработки на порту `7080`.

   ```sh
   docker run -d --name keycloak -p 7080:8080 \
     -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
     -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
     quay.io/keycloak/keycloak:{{< reuse "agw-docs/versions/keycloak.md" >}} start-dev
   ```

3. Установите [`jq`](https://jqlang.org/download/).
4. Скачайте дистрибутив Keycloak и извлеките каталог `bin` с [административным CLI `kcadm.sh`](https://www.keycloak.org/docs/latest/server_admin/#admin-cli). Добавьте каталог в `PATH`. Для CLI требуется Java 17 или новее.

   ```sh
   export KEYCLOAK_VERSION={{< reuse "agw-docs/versions/keycloak.md" >}}
   curl -sL https://github.com/keycloak/keycloak/releases/download/$KEYCLOAK_VERSION/keycloak-$KEYCLOAK_VERSION.tar.gz \
     | tar xz keycloak-$KEYCLOAK_VERSION/bin
   export PATH="$PWD/keycloak-$KEYCLOAK_VERSION/bin:$PATH"
   ```

## Шаг 1: Настройка области {#realm}

{{< reuse "agw-docs/snippets/te-keycloak-realm-setup.md" >}}

## Шаг 2: Настройка обмена токенами {#token-exchange}

1. Запустите демонстрационное приложение httpbin на порту `8000`. Оно возвращает заголовки запросов, позволяя увидеть передаваемый шлюзом токен.

   ```sh
   docker run -d --name httpbin -p 8000:8080 mccutchen/go-httpbin
   ```

2. Создайте файл конфигурации. Маршрут направляет запросы в httpbin, а политика `oauthTokenExchange` на бэкенде сначала обменивает входящий токен в Keycloak. Оболочка подставляет область и секрет клиента. Если Keycloak находится не по адресу `localhost:7080`, измените `host` и добавьте `backendTLS` при использовании HTTPS.

   ```sh
   cat > config.yaml <<EOF
   # yaml-language-server: \$schema=https://agentgateway.dev/schema/config
   gateways:
     default:
       port: 3000
   routes:
   - name: keycloak-backend
     backends:
     - host: localhost:8000
       policies:
         backendAuth:
           oauthTokenExchange:
             host: localhost:7080
             path: /realms/$REALM/protocol/openid-connect/token
             audiences:
             - backend
             scopes:
             - backend.read
             clientAuth:
               method: clientSecretBasic
               clientId: agentgateway
               clientSecret: $GATEWAY_CLIENT_SECRET
   EOF
   ```

   Описание настроек см. в разделе [Настройки Keycloak](#settings).

3. Во втором терминале перейдите в каталог с файлом `config.yaml` и запустите agentgateway с конфигурацией. Первый терминал оставьте для команд `curl`, чтобы переменная `INBOUND_TOKEN` оставалась там доступна.

   ```sh
   agentgateway -f config.yaml
   ```

## Шаг 3: Проверка обмена {#verify}

В первом терминале отправьте запрос к конечной точке httpbin `/headers` через шлюз с пользовательским токеном и декодируйте токен, полученный httpbin. Если с сохранения токена в переменную `$INBOUND_TOKEN` прошло более 5 минут, получите новый, повторив шаг 7 настройки области.

```sh
curl -s http://localhost:3000/headers \
  -H "authorization: Bearer $INBOUND_TOKEN" \
  | jq -r '.headers.Authorization[0] | sub("^Bearer ";"")' \
  | cut -d. -f2 \
  | jq -R 'gsub("-";"+") | gsub("_";"/") | . + ("=" * ((4 - (length % 4)) % 4)) | @base64d | fromjson | {aud, azp, sub, scope}'
```

Бэкенд получил токен после обмена для аудитории `backend` с авторизованной стороной `agentgateway`, а не отправленный вами токен.

```json
{
  "aud": "backend",
  "azp": "agentgateway",
  "sub": "d7386852-9a23-44b2-b8ea-a2d81f73a014",
  "scope": "backend.read profile email"
}
```

## Дальнейшие действия {#next-steps}

Сам обмен не проверяет входящий токен — это делает Keycloak. Чтобы отклонять недействительные или истёкшие токены в шлюзе до обращения к Keycloak, добавьте политику [аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}) на маршрут. Задайте в ней `preserveToken: true`, чтобы токен сохранялся в запросе к моменту обмена.

## Устранение неполадок {#troubleshooting}

Если Keycloak отклоняет обмен, шлюз возвращает `400` с телом `invalid request`. Ответ Keycloak записывается на уровне debug. Для просмотра запустите agentgateway с переменной окружения `RUST_LOG=info,agentgateway::http::auth::oauth=debug` и найдите `oauth token exchange rejected by authorization server` или `oauth token exchange rejected gateway credentials` в выводе.

{{< reuse "agw-docs/snippets/te-keycloak-errors.md" >}}

## Очистка {#cleanup}

1. Остановите agentgateway сочетанием `Ctrl+C` в его терминале и удалите контейнер httpbin.

   ```sh
   docker rm -f httpbin
   ```

2. Удалите ресурсы Keycloak. Если создавали тестовую область, удалите её. Иначе удалите клиент `agentgateway` и созданные области клиента. Если запускали локальный контейнер Keycloak, удалите его.

   ```sh
   kcadm.sh delete realms/$REALM
   docker rm -f keycloak
   ```

3. При необходимости удалите скачанный дистрибутив Keycloak.

   ```sh
   rm -rf keycloak-$KEYCLOAK_VERSION
   ```
