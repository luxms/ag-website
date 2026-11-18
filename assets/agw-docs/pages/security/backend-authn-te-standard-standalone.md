Обменивайте входящий токен на токен с областью доступа бэкенда через разрешение обмена токенами [RFC 8693](https://datatracker.ietf.org/doc/html/rfc8693).

## Об обмене {#about}

Разрешение `tokenExchange` используется по умолчанию в методе аутентификации в бэкенде `oauthTokenExchange`. Шлюз отправляет входящий токен серверу авторизации как `subject_token` и передаёт полученный токен бэкенду.

О разрешении JWT bearer, передающем входящий токен как `assertion`, см. [Разрешение JWT bearer]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/jwt-bearer/" >}}). Об обмене через границу доверия между двумя серверами авторизации см. [Cross App Access]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/cross-app-access/" >}}).

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/oauth-te-prereq-standalone.md" >}}

## Обмен токена {#exchange-a-token}

В этом примере пользователь аутентифицируется в Keycloak через один клиент, а шлюз обменивает его токен на токен для другого клиента бэкенда.

1. Запустите стек примера. Он запускает Keycloak на порту `7080` с заранее настроенной областью `backend-oauth` и эхо-сервис на порту `18080`, который возвращает полученные заголовки запроса.

   ```sh
   docker compose -f examples/traffic-token-exchange/oauth-rfc8693/docker-compose.yaml up -d
   ```

2. Изучите конфигурацию шлюза. Метод `oauthTokenExchange` указывает на конечную точку токенов Keycloak, аутентифицируется как конфиденциальный клиент `requester-client` и запрашивает токен для `audience=target-client`. Поскольку `grantType` не задано, шлюз использует стандартный обмен токенами RFC 8693. Полный набор полей см. в [справочнике конфигурации]({{< link-hextra path="/reference/configuration/" >}}).

   {{% github-yaml url="https://agentgateway.dev/examples/traffic-token-exchange/oauth-rfc8693/config.yaml" %}}

3. Сохраните конфигурацию в файл и запустите agentgateway.

   ```sh
   agentgateway -f config.yaml
   ```

4. В другом терминале получите пользовательский токен Keycloak для использования в качестве входящего токена.

   ```sh
   SUBJECT_TOKEN="$(curl -s http://localhost:7080/realms/backend-oauth/protocol/openid-connect/token \
     -u initial-client:initial-secret -d grant_type=password \
     -d username=testuser -d password=testpass | jq -r .access_token)"
   ```

5. Отправьте шлюзу запрос с токеном. Шлюз обменяет токен и передаст запрос эхо-сервису, который вернёт полученные заголовки.

   ```sh
   curl -s http://localhost:3000/exchange -H "authorization: Bearer $SUBJECT_TOKEN"
   ```

   Обратите внимание: в ответе заголовок `Authorization`, переданный вышестоящему сервису, содержит *другой* токен, а не отправленный вами.

   ```console
   ...
   URL=/exchange
   Method=GET
   RequestHeader=Authorization:Bearer eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUI...
   ...
   ```

6. Скопируйте полученный токен из заголовка `Authorization` предыдущего ответа и сохраните в переменную окружения.

   ```sh
   export FORWARDED_TOKEN=eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUI...
   ```

7. Декодируйте полезную нагрузку токена, чтобы подтвердить обмен. Команда выделяет сегмент полезной нагрузки JWT и декодирует его с помощью `jq`.

   ```sh
   echo "$FORWARDED_TOKEN" | cut -d. -f2 | jq -R 'gsub("-";"+") | gsub("_";"/") | . + ("=" * ((4 - (length % 4)) % 4)) | @base64d | fromjson'
   ```

   Полученный токен выдан областью `backend-oauth` для `aud=target-client`, а его авторизованная сторона (`azp`) — `requester-client` шлюза, а не исходный `initial-client`.

   ```json
   {
     "exp": 1783970031,
     "iat": 1783969731,
     "jti": "ntrtte:de1c05c3-64bb-999c-80ce-a5f165570c14",
     "iss": "http://localhost:7080/realms/backend-oauth",
     "aud": "target-client",
     "sub": "92e9b475-282b-4ec9-97f3-cc115ab69b70",
     "typ": "Bearer",
     "azp": "requester-client",
     "sid": "17cbdd1f-d8f0-48b8-9c7f-460fda591c69",
     "scope": ""
   }
   ```

## Другие примеры {#more-examples}

[Примеры `traffic-token-exchange`](https://github.com/agentgateway/agentgateway/tree/main/examples/traffic-token-exchange) в репозитории agentgateway также включают пример `extauthz`, где запрос обмена токенами формируется вручную через {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[внешнюю авторизацию]({{< link-hextra path="/documentation/configuration/security/authorization/external-authz/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[внешнюю авторизацию]({{< link-hextra path="/documentation/configuration/security/external-authz/" >}}){{< /version >}} и CEL вместо встроенного метода `oauthTokenExchange`.

### Пользовательские заголовки {#custom-headers}

Чтобы читать входящий токен из своего источника и размещать полученный токен не в заголовке `Authorization`, измените заголовок источника.

```yaml
backendAuth:
  oauthTokenExchange:
    host: idp.example.com:443
    path: /token
    policies:
      backendTLS: {}
    # Read the incoming token from a custom header and declare its token type.
    subjectToken:
      tokenType: urn:ietf:params:oauth:token-type:jwt
      source:
        header:
          name: x-subject-token
          prefix: "Bearer "
    # Place the exchanged token in a custom header instead of Authorization.
    authorizationLocation:
      header:
        name: x-upstream-auth
        prefix: "Bearer "
```

### Токены действующей стороны {#actor-tokens}

Только для разрешения обмена RFC 8693 можно передавать токен действующей стороны для [делегирования](https://datatracker.ietf.org/doc/html/rfc8693#section-1.1) (`actor_token` / `actor_token_type`). В отличие от токена субъекта, у него нет источника по умолчанию, поэтому нужно задать `source`.

```yaml
backendAuth:
  oauthTokenExchange:
    host: idp.example.com:443
    path: /token
    policies:
      backendTLS: {}
    actorToken:
      tokenType: urn:ietf:params:oauth:token-type:access_token
      source:
        header:
          name: x-actor-token
          prefix: "Bearer "
```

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
docker compose -f examples/traffic-token-exchange/oauth-rfc8693/docker-compose.yaml down
```
