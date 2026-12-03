---
title: Преобразования
weight: 12
description: "Изменяйте заголовки и тело запросов и ответов."
---

Применяется к: {{< badge content="Слушатель" path="/documentation/configuration/listeners/">}} {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Agentgateway использует шаблоны {{< gloss "Transformation" >}}преобразования{{< /gloss >}} на языке {{< gloss "CEL (Common Expression Language)" >}}Common Expression Language (CEL){{< /gloss >}}. CEL — быстрый, переносимый и безопасно исполняемый язык, расширяющий возможности декларативной конфигурации. Он позволяет создавать сложные выражения с удобным и понятным разработчику синтаксисом.

Подробнее об использовании CEL см. в следующих материалах:

- [Учебное руководство cel.dev](https://cel.dev/tutorials/cel-get-started-tutorial)
- [Справочник agentgateway](https://agentgateway.dev/docs/standalone/latest/reference/cel/)

> [!NOTE]
> Проверяйте выражения CEL во встроенной [песочнице CEL]({{< link-hextra path="/reference/cel/playground/" >}}) веб-интерфейса agentgateway перед использованием в конфигурации.

### Преобразование заголовков {#header-transformation}

Политики преобразования agentgateway позволяют добавлять, задавать и удалять заголовки запросов и ответов.

> [!NOTE]
> Для указания строкового значения заключите строку сначала в двойные кавычки `"`, затем в одинарные `'`. Тогда она интерпретируется как строка. Без кавычек или только с двойными кавычками значение интерпретируется как выражение CEL.

#### Преобразование заголовков маршрута {#route-level-header-transformation}

Преобразуйте заголовки после выбора маршрута. Настройте преобразование через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют ту же политику `transformations`, что и пример **Упрощённая конфигурация (LLM)** на вкладке **Файл конфигурации**.

1. Создайте конфигурацию с моделью LLM без политики преобразования. Политику вы добавите через веб-интерфейс.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPEN_AI_APIKEY"
   ```
2. Запустите agentgateway с этой конфигурацией.
3. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите плитку **Transformations**.
4. Разверните **Request transformations**. В **Add headers** добавьте следующие заголовки. Для каждого введите имя и выражение CEL, затем нажмите **Add**.
   1. `x-request-path` со значением `request.path`
   2. `x-client-ip` со значением `source.address`

   {{< reuse-image src="img/ui-llm-policy-transformations.png" srcDark="img/ui-llm-policy-transformations-dark.png" alt="Панель Transformations с настройкой заголовков запроса x-request-path и x-client-ip" >}}

5. Разверните **Response transformations**.
   1. В **Add headers** введите `x-response-code` и `string(response.code)`, затем нажмите **Add**.
   2. В **Remove headers** добавьте `server` и `x-content-type-options`. Для каждого введите имя и нажмите **Add**.

   {{< reuse-image src="img/ui-llm-policy-transformations-response.png" srcDark="img/ui-llm-policy-transformations-response-dark.png" alt="Панель Transformations с добавлением x-response-code и удалением двух заголовков ответа" >}}

6. Нажмите **Save policy**.

Политику преобразования также можно добавить в **MCP** > **Policies** или в **Route policies** именованного маршрута в **Traffic** > **Routes**. Пример **На основе маршрутов** использует встроенный бэкенд `ai`, редактируемый веб-интерфейсом только как YAML. Для него используйте вкладку **Файл конфигурации**.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    transformations:
      request:
        add:
          x-request-path: request.path
          x-client-ip: source.address
      response:
        add:
          x-response-code: 'string(response.code)'
        remove:
        - server
        - x-content-type-options
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPEN_AI_APIKEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    transformations:
      request:
        add:
          x-request-path: request.path
          x-client-ip: source.address
      response:
        add:
          x-response-code: 'string(response.code)'
        remove:
        - server
        - x-content-type-options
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
  - ai:
     name: openai
     provider:
       openAI:
         # Optional; overrides the model in requests
         model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
  policies:
    backendAuth:
      key: "$OPEN_AI_APIKEY"
    cors:
      allowOrigins:
        - "*"
      allowHeaders:
        - "*"
    transformations:
      request:
        add:
          x-request-path: request.path
          x-client-ip: source.address
      response:
        add:
          x-response-code: 'string(response.code)'
        remove:
        - server
        - x-content-type-options
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

При потоковых ответах LLM преобразования ответа могут читать поля LLM со стороны запроса, например `llm.provider`, `llm.requestModel` и `llm.streaming`. Поля, вычисляемые по ответу, например `llm.responseModel`, становятся доступны после разбора потока.

#### Преобразование заголовков слушателя {#listener-level-header-transformation}

Для преобразования заголовков до выбора маршрута примените политику на уровне слушателя:

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют ту же политику `transformations`, что и пример **Упрощённая конфигурация (LLM)** на вкладке **Файл конфигурации**.

1. Создайте конфигурацию с моделью LLM без политики преобразования. Политику вы добавите через веб-интерфейс.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPEN_AI_APIKEY"
   ```
2. Запустите agentgateway с этой конфигурацией.
3. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите плитку **Transformations**.
4. Разверните **Request transformations**. В **Add headers** введите имя `x-gateway` и выражение CEL `"agentgateway"`, затем нажмите **Add**. Двойные кавычки задают строку. Веб-интерфейс сохраняет значение как `'"agentgateway"'`.

   {{< reuse-image src="img/ui-llm-policy-transformations-listener.png" srcDark="img/ui-llm-policy-transformations-listener-dark.png" alt="Панель Transformations с заголовком запроса x-gateway" >}}

5. Нажмите **Save policy**.

Для примера **На основе маршрутов** добавьте политику на уровне шлюза.

1. Откройте **Traffic** > **Gateways** и нажмите **Edit gateway** у шлюза `default`.
2. Нажмите **Gateway policies**, затем плитку **Transformations**.
3. Разверните **Request transformations**. В **Add headers** введите имя `x-gateway` и выражение CEL `"agentgateway"`, нажмите **Add**, затем **Save**.
4. Закройте панель **Gateway policies** и нажмите **Save gateway**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    transformations:
      request:
        add:
          x-gateway: '"agentgateway"'
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPEN_AI_APIKEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    transformations:
      request:
        add:
          x-gateway: '"agentgateway"'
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
    transformations:
      request:
        add:
          x-gateway: '"agentgateway"'
routes:
- policies:
    backendAuth:
      key: "$OPEN_AI_APIKEY"
  backends:
  - ai:
     name: openai
     provider:
       openAI:
         model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

### Преобразование тела {#body-transformation}

Вы можете задать собственное тело запроса или ответа.

Если выражение CEL `body` возвращает строку или байты, результат заменяет исходное тело. При `null` тело не меняется. Для отправки JSON `null` верните строку `"null"`. Для очистки тела верните пустую строку. При ошибке выражения преобразование возвращает ошибку до замены тела.

> [!NOTE]
> Для указания строкового значения заключите строку сначала в двойные кавычки `"`, затем в одинарные `'`. Тогда она интерпретируется как строка. Без кавычек или только с двойными кавычками значение интерпретируется как выражение CEL.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют ту же политику `transformations`, что и пример **Упрощённая конфигурация (LLM)** на вкладке **Файл конфигурации**.

1. Создайте конфигурацию с моделью LLM без политики преобразования. Политику вы добавите через веб-интерфейс.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPEN_AI_APIKEY"
   ```
2. Запустите agentgateway с этой конфигурацией.
3. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите плитку **Transformations**.
4. Разверните **Request transformations** и введите `"Hello " + default(request.headers["x-user-name"], "guest")` в **Body expression**.
5. Разверните **Response transformations** и введите `"Response code: " + string(response.code)` в **Body expression**.
6. Нажмите **Save policy**.

Веб-интерфейс сохраняет выражение тела строкой в одинарных кавычках вместо блока `|`. Обе формы задают одинаковое выражение.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    transformations:
      request:
        body: |
          "Hello " + default(request.headers["x-user-name"], "guest")
      response:
        body: |
          "Response code: " + string(response.code)
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPEN_AI_APIKEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    transformations:
      request:
        body: |
          "Hello " + default(request.headers["x-user-name"], "guest")
      response:
        body: |
          "Response code: " + string(response.code)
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
- policies:
    transformations:
      request:
        body: |
          "Hello " + default(request.headers["x-user-name"], "guest")
      response:
        body: |
          "Response code: " + string(response.code)
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

## Условное выполнение {#conditional-execution}

Для преобразования только при выполнении условия CEL используйте `conditional`. Например, преобразуйте только внутренний трафик, сохраняя внешний без изменений. Подробнее см. [Условные политики]({{< link-hextra path="/documentation/configuration/policies/conditional-policies" >}}).

