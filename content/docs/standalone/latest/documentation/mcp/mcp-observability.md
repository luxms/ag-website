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
2. Найдите метрику `mcp_requests_total`. Она считает обработанные agentgateway запросы MCP и содержит метки с описанием каждого запроса, например:
   * `server`: MCP-сервер, использованный для запроса.
   * `method`: Вызванный метод MCP, например `tools/call` или `tools/list`.
   * `resource`: Имя вызванного инструмента или запрошенного ресурса.
   * `resource_type`: Тип ресурса, например `tool`, `prompt` или `resource`.

   Для подсчёта только вызовов инструментов отфильтруйте метрику по метке `method`.

## Просмотр трассировок {#view-traces}

1. {{< reuse "agw-docs/snippets/jaeger.md" >}}

2. Настройте прокси agentgateway для создания трассировок и их отправки встроенному агенту сбора OpenTelemetry. Пример использует политику трассировки входящего трафика. Параметры выборки и экспорта см. в разделе [Настройка трассировки]({{< link-hextra path="/documentation/observability/traces/setup/" >}}).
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

4. Откройте [песочницу agentgateway](http://localhost:15000/ui/mcp/playground/) и нажмите **Connect**. Затем выберите инструмент, например `echo`, введите сообщение и нажмите **Run Tool**.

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
