---
title: Настройка защитных правил CEL
weight: 20
description: "Отклоняйте вызовы инструментов MCP и маскируйте данные внутри процесса с помощью защитных правил на основе выражений CEL."
---

Отклоняйте вызовы инструментов Model Context Protocol (MCP) и маскируйте данные с помощью выражений Common Expression Language (CEL) внутри agentgateway. Защитные правила CEL не требуют внешнего сервера политик.

Обзор см. в разделе [Процессоры защитных правил]({{< link-hextra path="/documentation/mcp/guardrails/processors" >}}). Для использования внешнего сервера политик см. [Настройка удалённых защитных правил]({{< link-hextra path="/documentation/mcp/guardrails/setup" >}}).

В этом руководстве вы настроите три защитных правила CEL для инструмента `echo` тестового MCP-сервера:

* Отклонение сообщений с `DO_NOT_SEND` на этапе запроса.
* Маскирование адресов электронной почты перед передачей запроса MCP-серверу.
* Маскирование тестовых секретов в ответе перед возвратом клиенту.

## Перед началом {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Настройка защитных правил CEL {#set-up-cel-guardrails}

Защитные проверки CEL можно настроить в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Следующие шаги добавляют те же три обработчика, что и на вкладке **Файл конфигурации**. Веб-интерфейс сохраняет их в политике верхнего уровня `mcp.policies.mcpGuardrails`, действующей на весь трафик MCP.

1. Создайте файл `config.yaml` с локальным сервером MCP через stdio без защитных проверок. Проверки вы добавите в веб-интерфейсе.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
   mcp:
     targets:
     - name: everything
       stdio:
         cmd: npx
         args: ["@modelcontextprotocol/server-everything"]
   ```

2. Запустите agentgateway с файлом конфигурации.
   ```sh
   agentgateway -f config.yaml
   ```

3. Откройте [http://localhost:15000/ui/mcp/policies](http://localhost:15000/ui/mcp/policies) (**MCP** > **Policies**) и нажмите **MCP guardrails**.

4. Добавьте обработчик, отклоняющий сообщения с `DO_NOT_SEND`. Добавьте его первым, чтобы он проверял исходное сообщение до маскирования.
   1. Нажмите **Add processor**.
   2. В списке **Type** выберите **Expression**.
   3. В редакторе **Condition** введите следующее выражение.
      ```
      mcp.params.name == 'echo' && has(mcp.params.arguments) && has(mcp.params.arguments.message) && mcp.params.arguments.message.contains('DO_NOT_SEND')
      ```
   4. Оставьте действие **Reject** и в **Reject message** введите `Messages containing DO_NOT_SEND may not be sent upstream`.
   5. В **Method phases** оставьте метод `tools/call` с этапом **Request**.

   {{< reuse-image-light src="img/ui-mcp-guardrails-cel-reject.png" alt="Панель защитных проверок MCP. В Processor 1 выбран тип Expression с условием DO_NOT_SEND, действием Reject и сообщением об отказе" >}}
   {{< reuse-image-dark srcDark="img/ui-mcp-guardrails-cel-reject-dark.png" alt="Панель защитных проверок MCP. В Processor 1 выбран тип Expression с условием DO_NOT_SEND, действием Reject и сообщением об отказе" >}}

5. Добавьте обработчик, маскирующий адреса электронной почты в запросе.
   1. Нажмите **Add processor** и в списке **Type** выберите **Expression**.
   2. В редакторе **Condition** введите следующее выражение.
      ```
      mcp.params.name == 'echo' && has(mcp.params.arguments) && has(mcp.params.arguments.message)
      ```
   3. В списке **Action** выберите **Transform**.
   4. В редакторе **Transform** введите следующее выражение.
      ```
      mcp.params.with(p, p.merge({
        'arguments': p.arguments.merge({
          'message': p.arguments.message.regexReplaceAll(
            '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+[.][A-Za-z]{2,}',
            '[EMAIL]'
          )
        })
      }))
      ```
   5. В **Method phases** оставьте метод `tools/call` с этапом **Request**.

6. Добавьте обработчик, маскирующий демонстрационные секреты в ответе.
   1. Нажмите **Add processor** и в списке **Type** выберите **Expression**.
   2. В редакторе **Condition** введите `has(mcp.result.content)`.
   3. В списке **Action** выберите **Transform**.
   4. В редакторе **Transform** введите следующее выражение.
      ```
      mcp.result.with(r, r.merge({
        'content': r.content.map(item,
          item.type == 'text'
            ? item.merge({'text': item.text.regexReplaceAll(
                'demo-secret-[A-Za-z0-9]+', '[SECRET]'
              )})
            : item
        )
      }))
      ```
   5. В **Method phases** введите `tools/call`, выберите этап **Response** и нажмите **Add**. Теперь метод `tools/call` выполняется на этапе **Response**.

   {{< reuse-image-light src="img/ui-mcp-guardrails-cel-response.png" alt="Processor 3 на панели защитных проверок MCP. Выбрано действие Transform, задано выражение для маскирования демонстрационных секретов и указан метод tools/call для фазы Response" >}}
   {{< reuse-image-dark srcDark="img/ui-mcp-guardrails-cel-response-dark.png" alt="Processor 3 на панели защитных проверок MCP. Выбрано действие Transform, задано выражение для маскирования демонстрационных секретов и указан метод tools/call для фазы Response" >}}

7. Необязательно: чтобы проверить сгенерированный YAML перед сохранением, нажмите **View diff**.

8. Нажмите **Save policy**.

Возможность сохранения из веб-интерфейса зависит от режима хранения. См. [«Сохранение изменений из веб-интерфейса»]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Создайте файл `config.yaml` с локальным MCP-сервером stdio и тремя процессорами CEL в политике `mcpGuardrails` маршрута.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
   routes:
   - policies:
       cors:
         allowOrigins:
         - "*"
         allowHeaders:
         - mcp-protocol-version
         - content-type
         - mcp-session-id
         exposeHeaders:
         - "Mcp-Session-Id"
       mcpGuardrails:
         processors:
         # Reject before masking, so this rule sees the original message.
         - kind: expression
           methods:
             tools/call: request
           condition: >-
             mcp.params.name == 'echo' &&
             has(mcp.params.arguments) &&
             has(mcp.params.arguments.message) &&
             mcp.params.arguments.message.contains('DO_NOT_SEND')
           reject: "Messages containing DO_NOT_SEND may not be sent upstream"
         # Mask every email address in the message before it reaches the MCP server.
         - kind: expression
           methods:
             tools/call: request
           condition: >-
             mcp.params.name == 'echo' &&
             has(mcp.params.arguments) &&
             has(mcp.params.arguments.message)
           transform: >-
             mcp.params.with(p, p.merge({
               'arguments': p.arguments.merge({
                 'message': p.arguments.message.regexReplaceAll(
                   '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+[.][A-Za-z]{2,}',
                   '[EMAIL]'
                 )
               })
             }))
         # Mask demo secrets in every text block that a tool returns.
         - kind: expression
           methods:
             tools/call: response
           condition: has(mcp.result.content)
           transform: >-
             mcp.result.with(r, r.merge({
               'content': r.content.map(item,
                 item.type == 'text'
                   ? item.merge({'text': item.text.regexReplaceAll(
                       'demo-secret-[A-Za-z0-9]+', '[SECRET]'
                     )})
                   : item
               )
             }))
     backends:
     - mcp:
         targets:
         - name: everything
           stdio:
             cmd: npx
             args: ["@modelcontextprotocol/server-everything"]
   ```

   Следующая таблица описывает политику `mcpGuardrails`.

   | Параметр | Описание |
   |---------|-------------|
   | `kind: expression` | Выполняет процессор внутри процесса как выражение CEL. |
   | `methods` | Методы MCP, обрабатываемые процессором, и этап для каждого. `tools/call: request` запускает процессор перед передачей вызова MCP-серверу. `tools/call: response` — после получения результата от MCP-сервера. |
   | `condition` | Необязательное выражение CEL, которое должно вернуть `true` для срабатывания процессора. При `false` процессор пропускает сообщение без изменений. |
   | `reject` | Сообщение об отклонении для клиента. Первый процессор проверяет наличие `DO_NOT_SEND` до изменения сообщения маскированием. |
   | `transform` | Выражение CEL, заменяющее `mcp.params` (запрос) или `mcp.result` (ответ). Функция `merge` сохраняет остальные поля. Используйте `regexReplaceAll` для маскирования всех совпадений или `regexReplace` только для первого. |

2. Запустите agentgateway с файлом конфигурации.
   ```sh
   agentgateway -f config.yaml
   ```
{{% /tab %}}
{{< /tabs >}}

## Проверка защитных правил {#verify-the-guardrails}

1. Инициализируйте сеанс MCP и сохраните его идентификатор.
   ```sh
   export MCP_SESSION_ID=$(curl -s -D - http://localhost:3000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "MCP-Protocol-Version: 2025-03-26" \
     -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"curl","version":"1.0.0"}}}' \
     | grep -i "mcp-session-id:" | sed 's/.*: //' | tr -d '\r')
   echo $MCP_SESSION_ID
   ```

2. Отправьте `notifications/initialized`, чтобы завершить установление сеанса MCP перед вызовом инструментов.
   ```sh
   curl -s http://localhost:3000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "MCP-Protocol-Version: 2025-03-26" \
     -H "mcp-session-id: $MCP_SESSION_ID" \
     -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'
   ```

3. Вызовите инструмент `echo` с сообщением, содержащим два адреса электронной почты и два тестовых секрета.
   ```sh
   curl -s http://localhost:3000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "MCP-Protocol-Version: 2025-03-26" \
     -H "mcp-session-id: $MCP_SESSION_ID" \
     -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"echo","arguments":{"message":"Contact alice@example.com and bob@example.org; tokens demo-secret-abc and demo-secret-xyz"}}}'
   ```

   Убедитесь, что в результате замаскированы оба адреса и оба секрета. Защитное правило запроса маскирует адреса, а правило ответа — секреты. Ответ использует server-sent events (`Content-Type: text/event-stream`).
   ```console
   event: message
   data: {"jsonrpc":"2.0","id":2,"result":{"content":[{"type":"text","text":"Echo: Contact [EMAIL] and [EMAIL]; tokens [SECRET] and [SECRET]"}]}}
   ```

4. Вызовите `echo` с сообщением, содержащим `DO_NOT_SEND`.
   ```sh
   curl -s http://localhost:3000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "MCP-Protocol-Version: 2025-03-26" \
     -H "mcp-session-id: $MCP_SESSION_ID" \
     -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"echo","arguments":{"message":"DO_NOT_SEND alice@example.com"}}}'
   ```

   Убедитесь, что вызов отклонён до обращения к MCP-серверу. Результат инструмента содержит `isError: true` и настроенное сообщение об отклонении. Agentgateway возвращает это отклонение на этапе запроса как обычный JSON (`Content-Type: application/json`) с HTTP 200.
   ```console
   {"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"Messages containing DO_NOT_SEND may not be sent upstream"}],"isError":true}}
   ```

## Очистка {#cleanup}

{{< reuse "agw-docs/snippets/cleanup.md" >}}

1. Остановите процесс agentgateway сочетанием `Ctrl+C`.
2. Удалите файл конфигурации.
   ```sh
   rm config.yaml
   ```
