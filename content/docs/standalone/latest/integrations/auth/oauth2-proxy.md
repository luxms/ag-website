---
title: OAuth2 Proxy
weight: 25
description: Добавьте аутентификацию пользователей через GitHub, Google, Azure AD и других провайдеров OAuth, интегрировав agentgateway с OAuth2 Proxy.
---

Agentgateway может интегрироваться с [OAuth2 Proxy](https://oauth2-proxy.github.io/oauth2-proxy/) для аутентификации пользователей через GitHub, Google, Azure AD и других провайдеров OAuth. Agentgateway использует политику [внешней авторизации (`extAuthz`)]({{< link-hextra path="/documentation/configuration/security/authorization/external-authz" >}}), чтобы делегировать проверки аутентификации OAuth2 Proxy, который перенаправляет неаутентифицированных пользователей на страницу входа провайдера.

В этом руководстве в качестве примера используется GitHub. Для других провайдеров см. [Использование других провайдеров OAuth](#other-providers).

## Перед началом работы {#before-you-begin}

- [Установите agentgateway]({{< link-hextra path="/documentation/quickstart/" >}}).
- [Установите Docker](https://docs.docker.com/get-docker/) и убедитесь, что он запущен.
- Подготовьте учётную запись GitHub, чтобы создать приложение OAuth.

## Шаг 1: Создайте приложение GitHub OAuth {#step-1-create-a-github-oauth-application}

1. Перейдите в [настройки разработчика GitHub](https://github.com/settings/developers).
2. Нажмите **OAuth Apps** > **New OAuth App**.
3. Заполните сведения о приложении.
   - **Application name**: `agentgateway dev` или любое выбранное имя.
   - **Homepage URL**: `http://localhost:3000`
   - **Authorization callback URL**: `http://localhost:4180/oauth2/callback`
4. Нажмите **Register application**.
5. Скопируйте **Client ID**.
6. Нажмите **Generate a new client secret** и скопируйте **Client Secret**.

## Шаг 2: Подготовьте среду {#step-2-set-up-your-environment}

1. Создайте рабочий каталог.
   
   ```bash
   mkdir oauth2-proxy-test && cd oauth2-proxy-test
   ```

2. Сохраните учётные данные GitHub OAuth в переменных среды.

   ```bash
   export OAUTH2_PROXY_CLIENT_ID=<your-github-client-id>
   export OAUTH2_PROXY_CLIENT_SECRET=<your-github-client-secret>
   ```

3. Сгенерируйте случайный секрет cookie.

   ```bash
   export OAUTH2_PROXY_COOKIE_SECRET=$(python3 -c 'import os,base64; print(base64.b64encode(os.urandom(32)).decode()[:32])')
   ```

## Шаг 3: Запустите OAuth2 Proxy {#step-3-start-oauth2-proxy}

1. Запустите OAuth2 Proxy в Docker.

   ```bash
   docker run -d --name oauth2-proxy \
     -p 4180:4180 \
     --add-host=host.docker.internal:host-gateway \
     -e OAUTH2_PROXY_CLIENT_ID=$OAUTH2_PROXY_CLIENT_ID \
     -e OAUTH2_PROXY_CLIENT_SECRET=$OAUTH2_PROXY_CLIENT_SECRET \
     -e OAUTH2_PROXY_COOKIE_SECRET=$OAUTH2_PROXY_COOKIE_SECRET \
     -e OAUTH2_PROXY_COOKIE_SECURE=false \
     quay.io/oauth2-proxy/oauth2-proxy:latest \
     --provider=github \
     --email-domain='*' \
     --upstream=file:///dev/null \
     --http-address=0.0.0.0:4180 \
     --set-xauthrequest \
     --reverse-proxy=true
   ```

2. Убедитесь, что OAuth2 Proxy работает.

   ```bash
   docker logs oauth2-proxy
   ```

   Пример вывода:

   ```
   [2026/08/06 20:34:54] [oauthproxy.go:180] OAuthProxy configured for GitHub Client ID: $OAUTH2_PROXY_CLIENT_ID
   ```

## Шаг 4: Настройте agentgateway {#step-4-configure-agentgateway}

1. Создайте файл `config.yaml`. Конфигурация направляет запросы `/oauth2/*` в OAuth2 Proxy для обработки входа и обратных вызовов и защищает приложение MCP политикой `extAuthz`, которая проверяет аутентификацию и извлекает удостоверение пользователя.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     accessLog:
       add:
         # Log the authenticated user's GitHub username and email
         github.user: 'extauthz.githubUser'
         github.email: 'extauthz.githubEmail'
   
   gateways:
     default:
       port: 3000
       protocol: HTTP
   routes:
   # Route OAuth2 Proxy endpoints (login, callback, and so on)
   - name: oauth2-proxy
     matches:
     - path:
         pathPrefix: /oauth2
     policies:
       urlRewrite:
         authority: none
     backends:
     - host: localhost:4180
   
   # Protected MCP application
   - name: application
     backends:
     - mcp:
         targets:
         - name: everything
           stdio:
             cmd: npx
             args: ["@modelcontextprotocol/server-everything"]
     policies:
       cors:
         allowOrigins: ["*"]
         allowHeaders: ["*"]
         exposeHeaders: ["Mcp-Session-Id"]
       extAuthz:
         host: localhost:4180
         includeRequestHeaders:
         - cookie
         protocol:
           http:
             # Check authentication status
             path: '"/oauth2/auth"'
             # Redirect unauthenticated users to login
             redirect: '"/oauth2/start?rd=" + request.path'
             # Extract user info from OAuth2 Proxy response headers
             metadata:
               githubUser: response.headers["x-auth-request-user"]
               githubEmail: response.headers["x-auth-request-email"]
             addRequestHeaders:
               x-forwarded-host: request.host
             includeResponseHeaders:
             - x-auth-request-user
   ```

   {{< reuse "agw-docs/snippets/review-table.md" >}}

   | Настройка | Описание |
   |---------|-------------|
   | `frontendPolicies.accessLog.add` | Записывает имя пользователя GitHub и адрес электронной почты из аутентифицированных запросов. |
   | `routes` (`oauth2-proxy`) | Направляет запросы `/oauth2/*` в OAuth2 Proxy для обработки входа и обратных вызовов. |
   | `routes` (`application`) | Защищённая конечная точка MCP с внешней авторизацией. |
   | `extAuthz.host` | Адрес OAuth2 Proxy для проверок аутентификации. |
   | `extAuthz.protocol.http.path` | Конечная точка, которую OAuth2 Proxy использует для проверки аутентификации. |
   | `extAuthz.protocol.http.redirect` | Адрес перенаправления неаутентифицированных пользователей. |
   | `extAuthz.protocol.http.metadata` | Извлекает сведения о пользователе из заголовков ответа OAuth2 Proxy. |

2. Запустите agentgateway

   ```bash
   agentgateway -f config.yaml
   ```

## Шаг 6: Проверьте процесс аутентификации {#step-6-test-the-authentication-flow}

1. Отправьте неаутентифицированный запрос. Поскольку в запросе нет cookie сессии, agentgateway перенаправляет его в процесс входа.

   ```bash
   curl -i http://localhost:3000/mcp
   ```

   Пример вывода:

   ```
   HTTP/1.1 302 Found
   location: /oauth2/start?rd=/mcp
   ```

2. Проверьте процесс в браузере.
   1. Откройте [http://localhost:3000/mcp](http://localhost:3000/mcp).
   2. Вы будете перенаправлены в GitHub для аутентификации.
      
      {{< reuse-image src="/img/gh-oauth-app.png" srcDark="/img/gh-oauth-app.png" >}}

   3. После входа вы будете перенаправлены обратно к конечной точке MCP.
   
   4. В терминале, где работает agentgateway, просмотрите журналы. Обратите внимание на имя пользователя GitHub и адрес электронной почты в полях журнала доступа `github.user` и `github.email`.

      Пример вывода:

      ```
      2026-08-06T21:10:58.810727Z     info    request gateway=default/default listener=default route=default/application src.addr=[::1]:52638 http.method=GET http.host=localhost http.path=/ http.version=HTTP/1.1 http.status=406 protocol=mcp error="mcp: client must accept text/event-stream" reason=MCP duration=2ms github.user="<USERNAME>" github.email="<EMAIL@EXAMPLE.COM>"
      ```

## Использование других провайдеров OAuth {#other-providers}

OAuth2 Proxy поддерживает множество провайдеров. Для использования другого провайдера измените команду Docker из [шага 3](#step-3-start-oauth2-proxy).

{{< tabs >}}
{{% tab name="Google" %}}
```bash
docker run -d --name oauth2-proxy \
  -p 4180:4180 \
  --add-host=host.docker.internal:host-gateway \
  -e OAUTH2_PROXY_CLIENT_ID=$GOOGLE_CLIENT_ID \
  -e OAUTH2_PROXY_CLIENT_SECRET=$GOOGLE_CLIENT_SECRET \
  -e OAUTH2_PROXY_COOKIE_SECRET=$OAUTH2_PROXY_COOKIE_SECRET \
  -e OAUTH2_PROXY_COOKIE_SECURE=false \
  quay.io/oauth2-proxy/oauth2-proxy:latest \
  --provider=google \
  --email-domain='*' \
  --upstream=file:///dev/null \
  --http-address=0.0.0.0:4180 \
  --set-xauthrequest \
  --reverse-proxy=true
```
{{% /tab %}}
{{% tab name="Azure AD" %}}
```bash
docker run -d --name oauth2-proxy \
  -p 4180:4180 \
  --add-host=host.docker.internal:host-gateway \
  -e OAUTH2_PROXY_CLIENT_ID=$AZURE_CLIENT_ID \
  -e OAUTH2_PROXY_CLIENT_SECRET=$AZURE_CLIENT_SECRET \
  -e OAUTH2_PROXY_COOKIE_SECRET=$OAUTH2_PROXY_COOKIE_SECRET \
  -e OAUTH2_PROXY_COOKIE_SECURE=false \
  quay.io/oauth2-proxy/oauth2-proxy:latest \
  --provider=azure \
  --oidc-issuer-url=https://login.microsoftonline.com/$AZURE_TENANT_ID/v2.0 \
  --email-domain='*' \
  --upstream=file:///dev/null \
  --http-address=0.0.0.0:4180 \
  --set-xauthrequest \
  --reverse-proxy=true
```
{{% /tab %}}
{{< /tabs >}}

## Рекомендации для рабочей среды {#production-considerations}

При развёртывании в рабочей среде учитывайте следующее.

- Задайте `OAUTH2_PROXY_COOKIE_SECURE=true` и используйте HTTPS.
- Ограничьте `email-domain` доменом вашей организации.
- Используйте постоянный секрет cookie вместо случайно генерируемого.
- Дополнительные параметры безопасности см. в [документации OAuth2 Proxy](https://oauth2-proxy.github.io/oauth2-proxy/).

## Очистка {#cleanup}

1. Остановите и удалите контейнер OAuth2 Proxy.

   ```bash
   docker stop oauth2-proxy && docker rm oauth2-proxy
   ```

2. Удалите рабочий каталог с файлом конфигурации agentgateway.

   ```bash
   cd .. && rm -rf oauth2-proxy-test
   ```

3. В [настройках разработчика](https://github.com/settings/developers) своей учётной записи GitHub удалите приложение OAuth.

## Дополнительные сведения {#learn-more}

{{< cards >}}
  {{< card path="/documentation/configuration/security/authorization/external-authz" title="Внешняя авторизация" subtitle="Справочник конфигурации ExtAuthz" >}}
  {{< card path="/documentation/configuration/security/" title="Настройка безопасности" subtitle="Все параметры безопасности" >}}
  {{< card link="https://github.com/agentgateway/agentgateway/tree/v1.8.0/examples/traffic-oauth2-proxy" title="Пример traffic-oauth2-proxy" subtitle="Пример конфигурации agentgateway для запуска прокси OAuth2 с Docker Compose" >}}
{{< /cards >}}
