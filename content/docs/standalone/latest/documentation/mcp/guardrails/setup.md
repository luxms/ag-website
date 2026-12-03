---
title: Настройка удалённых защитных правил
weight: 30
description: "Проверяйте и изменяйте вызовы методов MCP с помощью внешнего сервера политик ExtMCP."
---

Проверяйте, изменяйте или отклоняйте вызовы Model Context Protocol (MCP) с помощью внешнего сервера политик ExtMCP.

Обзор см. в разделе [Процессоры защитных правил]({{< link-hextra path="/documentation/mcp/guardrails/processors" >}}). Для выполнения защитных правил внутри agentgateway см. [Настройка защитных правил CEL]({{< link-hextra path="/documentation/mcp/guardrails/cel" >}}).

В этом руководстве вы направите запросы `tools/call` и `tools/list` через тестовый сервер ExtMCP. Он запрещает инструменты с `forbidden` в имени и дополняет описание каждого инструмента в ответах `tools/list`.

## Перед началом {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Настройка удалённых защитных правил {#set-up-remote-guardrails}

1. Запустите тестовый сервер политик ExtMCP. В примере используется готовый gRPC-сервер, который запрещает `tools/call` для инструментов с `forbidden` в имени и добавляет ` [extmcp]` к каждому описанию инструмента в ответах `tools/list`. Сервер слушает порт `9001`.
   ```sh
   docker run --rm -p 9001:9001 gcr.io/solo-public/docs/testbox:latest
   ```

   > [!NOTE]
   > **Создание собственного сервера ExtMCP**: тестовый сервер предназначен только для демонстрации. Для создания собственного реализуйте gRPC-сервис `ExtMcp` из [определения протокола ExtMCP](https://github.com/agentgateway/agentgateway/blob/v1.8.0/crates/protos/proto/ext_mcp.proto). Сервис содержит два метода:
   >
   > * `CheckRequest`: Вызывается на этапе запроса, до обращения к MCP-бэкенду. Верните запрос без изменений, изменённые `params` или `AuthorizationError` для запрета вызова.
   > * `CheckResponse`: Вызывается на этапе ответа, после получения результата от MCP-бэкенда. Верните ответ без изменений, изменённый `result` или `AuthorizationError` для запрета вызова.
   >
   > Сгенерируйте привязки gRPC из proto-файла и реализуйте оба метода. Предоставьте их по незашифрованному HTTP/2 (h2c) на порту подключения agentgateway. Подробнее о сообщениях запросов и ответов, результатах и кодах ошибок см. в разделе [Процессоры защитных правил]({{< link-hextra path="/documentation/mcp/guardrails/processors" >}}).

2. В другом терминале создайте файл `config.yaml`. MCP-бэкенд предоставляет локальный MCP-сервер stdio, а политика `mcpGuardrails` маршрута направляет выбранные методы MCP через сервер ExtMCP.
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
         - kind: remote
           host: "localhost:9001"
           failureMode: failClosed
           methods:
             tools/call: request
             tools/list: response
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
   | `kind: remote` | Использует удалённый gRPC-сервер ExtMCP для выполнения процессора. |
   | `host` | Адрес сервера политик ExtMCP. В примере указан тестовый сервер из предыдущего шага. |
   | `failureMode: failClosed` | Запрещает запросы, если сервер политик недоступен или возвращает ошибку. Чтобы разрешать их, задайте `failOpen`. |
   | `methods` | Методы MCP и этапы, отправляемые серверу политик. `tools/call: request` проверяет вызовы инструментов перед передачей. `tools/list: response` фильтрует или дополняет списки инструментов после ответа бэкенда. См. [Методы и этапы]({{< link-hextra path="/documentation/mcp/guardrails/processors/#methods" >}}). |

3. Запустите agentgateway с файлом конфигурации.
   ```sh
   agentgateway -f config.yaml
   ```

## Проверка защитных правил {#verify-the-guardrails}

Убедитесь, что сервер политик проверяет `tools/call` и изменяет ответы `tools/list`.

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

   Пример вывода:
   ```console
   06a47098-e176-4874-a1e6-fcd6056fcd4a
   ```

2. Отправьте уведомление `notifications/initialized` для завершения установления сеанса MCP. До окончания инициализации MCP-сервер не отвечает на другие запросы, например `tools/list`.
   ```sh
   curl -s http://localhost:3000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "MCP-Protocol-Version: 2025-03-26" \
     -H "mcp-session-id: $MCP_SESSION_ID" \
     -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'
   ```

   Команда ничего не выводит.

3. Получите список инструментов. Убедитесь, что описание каждого заканчивается на ` [extmcp]`, добавленное сервером политик на этапе ответа.
   ```sh
   curl -s http://localhost:3000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "MCP-Protocol-Version: 2025-03-26" \
     -H "mcp-session-id: $MCP_SESSION_ID" \
     -d '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
   ```

   Пример вывода:
   ```console {hl_lines=[2]}
   event: message
   data: {"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"echo","title":"Echo Tool","description":"Echoes back the input string [extmcp]",...}]}}
   ```

4. Вызовите инструмент, имя которого содержит `forbidden`. Убедитесь, что сервер политик отклоняет вызов. Agentgateway возвращает результат инструмента с `isError: true` и кодом HTTP `200`, поэтому клиенты MCP показывают ошибку инструмента. См. [«Ошибки вызовов инструментов»]({{< link-hextra path="/documentation/mcp/spec-compatibility/#tool-call-error-results" >}}).
   ```sh
   curl -s http://localhost:3000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "MCP-Protocol-Version: 2025-03-26" \
     -H "mcp-session-id: $MCP_SESSION_ID" \
     -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"forbidden-tool","arguments":{}}}'
   ```

   Пример вывода:
   ```console
   {"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"tool forbidden-tool is not allowed"}],"isError":true}}
   ```

5. Вызовите разрешённый инструмент, например `echo`. Убедитесь, что вызов успешен.
   ```sh
   curl -s http://localhost:3000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "MCP-Protocol-Version: 2025-03-26" \
     -H "mcp-session-id: $MCP_SESSION_ID" \
     -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"echo","arguments":{"message":"hello"}}}'
   ```

   Пример вывода:
   ```console
   event: message
   data: {"jsonrpc":"2.0","id":4,"result":{"content":[{"type":"text","text":"Echo: hello"}]}}
   ```

## Очистка {#cleanup}

{{< reuse "agw-docs/snippets/cleanup.md" >}}

1. Остановите процесс agentgateway сочетанием `Ctrl+C`.
2. Остановите тестовый сервер ExtMCP сочетанием `Ctrl+C` в его терминале.
3. Удалите файл конфигурации.
   ```sh
   rm config.yaml
   ```
