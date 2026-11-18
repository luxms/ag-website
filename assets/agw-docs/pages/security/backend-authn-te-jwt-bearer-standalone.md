Обменивайте входящий токен на токен с областью доступа бэкенда через разрешение JWT bearer [RFC 7523](https://datatracker.ietf.org/doc/html/rfc7523).

## Об обмене {#about}

Разрешение `jwtBearer` отправляет входящий токен серверу авторизации как `assertion` вместо `subject_token`. Используйте, когда входящий токен — JWT, выданный провайдером удостоверений, которому доверяет сервер авторизации, но который сам не выдавал токен бэкенда.

Об обмене RFC 8693 по умолчанию см. [Стандартный обмен токенами]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/standard/" >}}). Об обмене через границу доверия между двумя серверами авторизации см. [Cross App Access]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/cross-app-access/" >}}).

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/oauth-te-prereq-standalone.md" >}}

## Обмен токена {#exchange-a-token}

Задайте `grantType: jwtBearer` для использования разрешения JWT bearer RFC 7523, отправляющего входящий токен как `assertion` вместо `subject_token`. Сервер авторизации должен доверять издателю, подписавшему входящий токен. В примере используется стек Keycloak с двумя областями: `idp` выдаёт утверждение, а `backend-oauth` доверяет ему и создаёт токен вышестоящего сервиса.

1. Запустите стек примера: Keycloak 26.5 с двумя областями и эхо-сервис на порту `18080`.

   ```sh
   docker compose -f examples/traffic-token-exchange/jwt-authz-grant/docker-compose.yaml up -d
   ```

2. Изучите конфигурацию шлюза. Маршрут `/jwt-bearer-kc` выполняет полный обмен с настоящим Keycloak; маршруты `/jwt-bearer` и `/obo` указывают на имитируемую конечную точку токенов, записывающую точный запрос шлюза. Полный набор полей см. в [справочнике конфигурации]({{< link-hextra path="/reference/configuration/" >}}).

   {{% github-yaml url="https://agentgateway.dev/examples/traffic-token-exchange/jwt-authz-grant/config.yaml" %}}

3. Сохраните конфигурацию в файл и запустите agentgateway.

   ```sh
   agentgateway -f config.yaml
   ```

4. Получите утверждение из области `idp`.

   ```sh
   ASSERTION="$(curl -s http://localhost:7080/realms/idp/protocol/openid-connect/token \
     -u idp-app:idp-secret -d grant_type=password \
     -d username=idpuser -d password=idppass | jq -r .access_token)"
   ```

5. Отправьте запрос на маршрут `/jwt-bearer-kc`. Шлюз предъявит утверждение области `backend-oauth` через разрешение JWT bearer и передаст созданный токен вышестоящему сервису.

   ```sh
   curl -s http://localhost:3000/jwt-bearer-kc -H "authorization: Bearer $ASSERTION"
   ```

   Обратите внимание: в ответе заголовок `Authorization`, переданный вышестоящему сервису, содержит *другой* токен, а не отправленное утверждение.

6. Скопируйте полученный токен из заголовка `Authorization` предыдущего ответа и сохраните в переменную окружения.

   ```sh
   export FORWARDED_TOKEN=eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUI...
   ```

7. Декодируйте полезную нагрузку токена, чтобы подтвердить обмен. Команда выделяет сегмент полезной нагрузки JWT и декодирует его с помощью `jq`.

   ```sh
   echo "$FORWARDED_TOKEN" | cut -d. -f2 | jq -R 'gsub("-";"+") | gsub("_";"/") | . + ("=" * ((4 - (length % 4)) % 4)) | @base64d | fromjson'
   ```

   Утверждение выдано областью `idp`, а полученный токен — областью `backend-oauth` для `aud=target-client`.

   ```json
   {
     "exp": 1783970287,
     "iat": 1783969987,
     "jti": "trrtag:51429e75-075b-df43-fa76-b3d913d71847",
     "iss": "http://localhost:7080/realms/backend-oauth",
     "aud": "target-client",
     "sub": "e2afe4ff-bf5d-45fb-bf44-9ec346fd0818",
     "typ": "Bearer",
     "azp": "requester-client",
     "scope": ""
   }
   ```

## Microsoft Entra on-behalf-of {#entra-obo}

Разрешение JWT bearer используется и в [потоке Microsoft Entra on-behalf-of](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-on-behalf-of-flow). Используйте `clientSecretPost` для отправки учётных данных клиента в теле запроса и `additionalParams` для параметра провайдера `requested_token_use`. Значения в `additionalParams` — выражения CEL, поэтому строковый литерал требует внутренних кавычек.

```yaml
backendAuth:
  oauthTokenExchange:
    host: login.microsoftonline.com:443
    path: /<TENANT_ID>/oauth2/v2.0/token
    policies:
      backendTLS: {}
    grantType: jwtBearer
    clientAuth:
      clientId: $CLIENT_ID
      clientSecret: $CLIENT_SECRET
      method: clientSecretPost
    scopes:
    - https://graph.microsoft.com/.default
    additionalParams:
      requested_token_use: '"on_behalf_of"'
```

Пример `jwt-authz-grant` содержит маршрут `/obo` и имитируемую конечную точку токенов для просмотра точного запроса on-behalf-of, отправляемого шлюзом. Подробнее см. [README примера](https://github.com/agentgateway/agentgateway/tree/main/examples/traffic-token-exchange/jwt-authz-grant).

## Аутентификация шлюза на конечной точке токенов {#authenticate-the-gateway-to-the-token-endpoint}

{{< reuse "agw-docs/snippets/oauth-te-client-auth-standalone.md" >}}

## Справочник конфигурации {#configuration-reference}

{{< reuse "agw-docs/snippets/oauth-te-fields-standalone.md" >}}

## Дальнейшие действия {#next-steps}

- В статье [Защита агентов ИИ от доступа к конфиденциальным учётным данным](https://agentgateway.dev/blog/2026-07-12-agentgateway-token-exchange-jwt-assertion-entra-obo/) описаны обмен токенами, утверждение JWT и Entra on-behalf-of.
- Проверяйте входящие JWT политикой {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}}.

## Очистка {#cleanup}

Остановите шлюз с помощью `Ctrl+C`, затем удалите стек примера.

```sh
docker compose -f examples/traffic-token-exchange/jwt-authz-grant/docker-compose.yaml down
```
