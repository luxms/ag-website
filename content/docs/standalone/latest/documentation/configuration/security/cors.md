---
title: CORS
weight: 50
description: "Настройте политики совместного использования ресурсов между источниками для управления междоменными запросами."
---

Применяется к: {{< badge content="Слушатель" path="/documentation/configuration/listeners/">}} {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

## О CORS {#about-cors}

{{< gloss "CORS (Cross-Origin Resource Sharing)" >}}Совместное использование ресурсов между источниками (CORS){{< /gloss >}} — механизм безопасности браузера, позволяющий серверу управлять доступом источников к ресурсам другого домена. По умолчанию браузеры разрешают запросы только к ресурсам того же домена, что и исходная веб-страница. Доступ к страницам и ресурсам другого домена ограничен для предотвращения угроз безопасности, например подделки межсайтовых запросов (CSRF).

Когда в браузере включён CORS и возникает запрос к другому домену, браузер проверяет, разрешён ли он. Обычно для этого отправляется предварительный запрос (HTTP-метод `OPTIONS`) серверу или сервису, предоставляющему ресурс. Сервис возвращает методы, разрешённые для фактического межсайтового запроса, например GET и POST. Если запрос к другому домену разрешён, ответ содержит заголовки CORS, указывающие браузеру порядок его выполнения. Обычно они задают источник, которому разрешён доступ к ресурсу, а также необходимые учётные данные или заголовки запроса.

Следующая диаграмма показывает пример обработки запроса CORS:
```mermaid
sequenceDiagram
    participant B as Browser (JavaScript)
    participant AGW as Agentgateway Proxy
    participant Backend as Backend Service<br/>(LLM / MCP / Agent)

    Note over B,Backend: CORS Preflight Flow

    B->>AGW: OPTIONS /api (Preflight)<br/>Origin: https://app.example.com
    AGW->>AGW: Check origin against<br/>allowOrigins list

    alt Origin Allowed
        AGW-->>B: 200 OK<br/>access-control-allow-origin: https://app.example.com<br/>access-control-allow-methods: GET, POST, OPTIONS<br/>access-control-allow-headers: Authorization, Content-Type<br/>access-control-max-age: 86400
        B->>AGW: POST /api (Actual Request)<br/>Origin: https://app.example.com<br/>Authorization: Bearer <token>
        AGW->>Backend: Forward request
        Backend-->>AGW: Response
        AGW-->>B: Response + CORS headers
    else Origin NOT Allowed
        AGW-->>B: 200 OK (no CORS headers)<br/>Browser blocks the response
        Note over B: Browser denies access<br/>to response data
    end
```

Предварительный запрос необязателен. Браузеры также могут отправлять межсайтовый запрос напрямую. Однако доступ к ресурсу предоставляется только при наличии заголовков CORS в ответе. Если предварительный запрос не возвращает эти заголовки, браузер запрещает доступ к ресурсу другого домена.

Политики CORS обычно ограничивают доступ к серверным ресурсам из JavaScript, встроенного в веб-страницу, например:

* JavaScript страницы `example.com` обращается к другому домену, например `api.com`.
* JavaScript страницы `example.com` обращается к другому поддомену, например `api.example.com`.
* JavaScript страницы `example.com` обращается к другому порту, например `example.com:3001`.
* JavaScript страницы `https://example.com` обращается к ресурсам по другому протоколу, например `http://example.com`.

> [!TIP]
> Запросы, нарушающие политику CORS, всё равно получают ответы, но браузер отклоняет их. Поэтому проверка `cors` инструментами вроде `curl` может вводить в заблуждение: `curl` не учитывает заголовки CORS.

- `allowOrigins`
- `allowMethods`
- `allowHeaders`
- `exposeHeaders`
- `allowCredentials`
- `maxAge`

Agentgateway передаёт `maxAge` в секундах. Например, `maxAge: 10m` даёт заголовок `access-control-max-age: 600`.

CORS можно настроить через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют ту же политику CORS, что и пример **Упрощённая конфигурация (LLM)** на вкладке **Файл конфигурации**.

1. Создайте конфигурацию с моделью LLM без политики CORS. Политику вы добавите через веб-интерфейс.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   ```
2. Запустите agentgateway с этой конфигурацией.
3. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите плитку **CORS**.
4. Заполните форму CORS.
   1. В **Allowed origins** введите `https://chat.example.com` и нажмите **Add**.
   2. В **Allowed methods** выберите **POST** и **OPTIONS** и снимите **GET**.
   3. В **Allowed headers** снимите **Allow all request headers**. Затем в **Header allowlist** нажмите подсказки `authorization` и `content-type`.
   4. В **Expose headers** нажмите подсказку `x-request-id`.
   5. Выберите **Allow credentials**.
   6. Введите `10m` в **Max age**.

   {{< reuse-image src="img/ui-llm-policy-cors.png" srcDark="img/ui-llm-policy-cors-dark.png" alt="Панель политики CORS с разрешённым источником, методами POST и OPTIONS и разрешёнными заголовками authorization и content-type" >}}

   {{< reuse-image src="img/ui-llm-policy-cors-bottom.png" srcDark="img/ui-llm-policy-cors-bottom-dark.png" alt="Панель политики CORS с открытым заголовком x-request-id, параметром Allow credentials и сроком 10m" >}}

5. Нажмите **Save policy**.

Политику CORS также можно добавить в **MCP** > **Policies** или в разделе **Route policies** маршрута в **Traffic** > **Routes**.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    cors:
      allowOrigins:
      - https://chat.example.com
      allowMethods:
      - POST
      - OPTIONS
      allowHeaders:
      - authorization
      - content-type
      exposeHeaders:
      - x-request-id
      allowCredentials: true
      maxAge: 10m
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    cors:
      allowOrigins:
      - https://chat.example.com
      allowMethods:
      - POST
      - OPTIONS
      allowHeaders:
      - authorization
      - content-type
      exposeHeaders:
      - x-request-id
      allowCredentials: true
      maxAge: 10m
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: api.example.com:443
  policies:
    cors:
      allowOrigins:
      - https://app.example.com
      allowMethods:
      - GET
      - POST
      - OPTIONS
      allowHeaders:
      - authorization
      - content-type
      exposeHeaders:
      - x-request-id
      allowCredentials: true
      maxAge: 100s
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

## CORS и аутентификация {#authentication}

Политика `cors` выполняется перед политиками аутентификации и авторизации на том же уровне, например `jwtAuth`, `apiKey`, `basicAuth`, `extAuthz` и `authorization`. От этого порядка зависит следующее.

* Для предварительного запроса не нужны учётные данные. Политика `cors` отвечает на предварительный запрос до аутентификации.
* Когда политика аутентификации или авторизации отклоняет основной запрос, ответ об ошибке, например `401`, всё равно содержит заголовки CORS. Браузер может прочитать ответ вместо сообщения об ошибке CORS.

Политики шлюза выполняются перед политиками маршрута. Если задать `cors` на маршруте, а строгую аутентификацию, например `gateways.default.jwtAuth`, на шлюзе, политика шлюза отклонит предварительный запрос с ответом `401` без заголовков CORS. Чтобы пропустить предварительный запрос, добавьте `cors` и на шлюзе, в поле `gateways.<name>.cors`.
