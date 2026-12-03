---
title: Наблюдаемость MCP
weight: 70
description: "Отслеживайте вызовы инструментов MCP с помощью метрик, журналов и распределённых трассировок agentgateway."
---

Изучите метрики, журналы и трассировки MCP.

## Перед началом {#before-you-begin}

Выполните инструкции одного из руководств MCP, например [stdio]({{< link-hextra path="/integrations/mcp/servers/stdio/" >}}). В этом руководстве используется песочница agentgateway для обращения к серверу инструментов MCP и создания метрик, журналов и трассировок.

## Просмотр метрик MCP {#view-mcp-metrics}

На конечной точке метрик agentgateway доступны метрики MCP, например число выполненных вызовов инструментов.

1. Откройте [конечную точку метрик](http://localhost:15020/metrics).
2. Найдите метрику `agentgateway_mcp_requests_total`. Она учитывает обработанные agentgateway запросы MCP и содержит метки, описывающие каждый запрос:
   * `server`: MCP-сервер, использованный для запроса.
   * `method`: Вызванный метод MCP, например `tools/call` или `tools/list`.
   * `resource`: Имя вызванного инструмента или запрошенного ресурса.
   * `resource_type`: Тип ресурса, например `tool`, `prompt` или `resource`.
   * `outcome`: результат запроса. Agentgateway проверяет условия в указанном порядке и использует первое совпадение. Например, ответ с кодом HTTP 5xx и ошибкой JSON-RPC учитывается как `gateway_error`.
     1. `gateway_error`: agentgateway вернул ошибку запроса или ответ имеет статус HTTP 4xx либо 5xx.
     2. `protocol_error`: ответ содержит ошибку JSON-RPC.
     3. `tool_error`: запрос `tools/call`, в результате инструмента указано `isError: true`.
     4. `success`: запрос `tools/call` вернул результат без `isError: true`, либо запрос с другим методом получил код HTTP 2xx.
     5. `unknown`: ни одно из предыдущих условий не выполнено. Например, `tools/call` без результата инструмента учитывается как `unknown` даже при коде HTTP 2xx.

   Чтобы считать только вызовы инструментов, отфильтруйте метрику по метке `method`. Чтобы найти ошибки инструментов, используйте метку `outcome`, например `outcome="tool_error"`.

## Просмотр трассировок {#view-traces}

1. {{< reuse "agw-docs/snippets/jaeger.md" >}}

2. Настройте прокси agentgateway на отправку трассировок встроенному коллектору OpenTelemetry. В этом примере используется политика трассировки фронтенда. О параметрах выборки и экспорта см. [«Настройка трассировки»]({{< link-hextra path="/documentation/observability/traces/setup/" >}}). В этом примере слушателю MCP также назначена политика `cors`. Песочница работает в браузере на порту 15000 и обращается к слушателю MCP на порту 3000, поэтому слушатель должен разрешать этот источник. Источник должен точно совпадать с адресом в браузере. Если вместо `localhost` вы открываете `http://127.0.0.1:15000`, измените `allowOrigins` соответственно.
   ```yaml
   cat <<EOF > config.yaml
   # yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     tracing:
       host: localhost:4317
       protocol: grpc
       randomSampling: true
   mcp:
     port: 3000
     policies:
       cors:
         allowOrigins:
         - http://localhost:15000
         allowMethods:
         - GET
         - POST
         allowHeaders:
         - "*"
         exposeHeaders:
         - Mcp-Session-Id
     targets:
     - name: everything
       stdio:
         cmd: npx
         args: ["@modelcontextprotocol/server-everything"]
   EOF
   ```

3. Запустите прокси agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```

4. Откройте [веб-интерфейс agentgateway](http://localhost:15000/ui/) и перейдите к **MCP** > **Tool Playground**. Нажмите **Initialize**. Выберите инструмент, например `echo`, из списка **Tool**, введите любое сообщение и нажмите **Call tool**.

5. Откройте [веб-интерфейс Jaeger](http://localhost:16686/search) и выберите операцию `tools/call everything_echo`. Убедитесь, что видны трассировки вызова инструмента MCP. Имена операций имеют формат `<method> <target>_<tool>`.


## Просмотр журналов {#view-logs}

Agentgateway автоматически пишет журналы в stdout. При локальном запуске в выводе командной строки видна запись для каждого запроса к agentgateway.

Пример успешного вызова инструмента MCP:
```
INFO request ... protocol=mcp mcp.method.name=tools/call mcp.target=everything gen_ai.tool.name=echo mcp.session.id=6b497ee9-3710-428a-96d2-31ebeab73dcd trace.id=286cb6c44380a45e1f77f29ce4d146fd span.id=f7f30629c29d9089
```

### Поля журналов MCP {#mcp-logging-fields}

Agentgateway добавляет в структурированные журналы следующие поля MCP:

| Поле | Описание |
|-------|-------------|
| `mcp.method.name` | Вызываемый метод MCP, например `initialize`, `tools/list` или `tools/call`. |
| `mcp.session.id` | Уникальный идентификатор сеанса соединения MCP. |
| `mcp.target` | Имя целевого MCP-сервера. |
| `mcp.resource.type` | Тип ресурса, например `tool`, `prompt`, `resource` или `templates`. |
| `mcp.resource.uri` | URI запрашиваемого ресурса. Добавляется для запросов ресурсов. |
| `gen_ai.tool.name` | Имя вызываемого инструмента. Добавляется для запросов вызова инструментов. |

Эти поля входят в стандартные структурированные журналы и автоматически записываются для каждого запроса MCP. Для дополнительной настройки журналов доступа используйте [выражения CEL]({{< link-hextra path="/reference/cel/variables" >}}) для фильтрации записываемых запросов и добавления полей, доступных после запроса и не включённых по умолчанию. Например, следующая политика журналов доступа оставляет только вызовы инструментов и добавляет их аргументы и результат к каждой записи:

```yaml
frontendPolicies:
  accessLog:
    filter: 'mcp.methodName == "tools/call"'
    add:
      tool_args: 'mcp.tool.arguments'
      tool_result: 'mcp.tool.result'
      tool_error: 'mcp.tool.error'
```

Следующие переменные CEL доступны в политиках журналов доступа, но **не входят** в стандартные структурированные журналы:

| Переменная | Доступность | Описание |
|----------|-------------|-------------|
| `mcp.methodName` | Во время запроса | Имя метода MCP JSON-RPC, например `tools/call` или `tools/list`. |
| `mcp.sessionId` | После запроса | Идентификатор сеанса MCP. |
| `mcp.tool.name` | Во время запроса | Имя вызываемого инструмента. |
| `mcp.tool.target` | Во время запроса | Целевой бэкенд, обрабатывающий вызов инструмента. |
| `mcp.tool.arguments` | После запроса | Аргументы JSON, переданные вызову инструмента. |
| `mcp.tool.result` | После запроса | Данные результата вызова инструмента. |
| `mcp.tool.error` | После запроса | Данные ошибки вызова инструмента. |
| `mcp.toolsList` | После запроса | Результат `tools/list`, возвращённый клиенту. |
| `mcp.promptsList` | После запроса | Результат `prompts/list`, возвращённый клиенту. |
| `mcp.resourcesList` | После запроса | Результат `resources/list`, возвращённый клиенту. |
| `mcp.resourceTemplatesList` | После запроса | Результат `resources/templates/list`, возвращённый клиенту. |

Переменные результатов списков содержат список, полученный клиентом, а не исходный ответ каждого MCP-сервера. Записи, запрещённые политиками авторизации MCP, удалены. Для бэкенда с несколькими целями списки объединяются, а имена могут содержать префикс цели. Например, следующая политика журналов доступа добавляет список инструментов к записи каждого запроса `tools/list`:

```yaml
frontendPolicies:
  accessLog:
    filter: 'mcp.methodName == "tools/list"'
    add:
      tools: 'mcp.toolsList'
```

> [!CAUTION]
> Списки могут быть большими, а всё содержимое записывается в каждую подходящую запись журнала. Фильтруйте по имени метода, чтобы записывать только нужные запросы списков.

Полный список переменных см. в [справочнике переменных CEL]({{< link-hextra path="/reference/cel/variables" >}}).
