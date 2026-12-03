Используйте исполняемый файл agentgateway для проксирования запросов к открытому тестовому серверу MCP `server-everything`. Затем опробуйте инструмент на встроенной площадке тестирования agentgateway.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/quickstart/install-prereq.md" >}}

## Порядок действий {#steps}

{{< version include-if="1.2.x,1.1.x,1.0.x" >}}
{{% steps %}}

### Шаг 1: Создайте конфигурацию {#step-1-create-the-configuration}

Создайте `config.yaml`, определяющий цель MCP для тестового сервера `server-everything`. Эта конфигурация использует упрощённый формат MCP.

```yaml
cat > config.yaml << 'EOF'
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

mcp:
  port: 3000
  targets:
  - name: server-everything
    stdio:
      cmd: npx
      args:
      - -y
      - "@modelcontextprotocol/server-everything"
EOF
```

You can also connect to a remote MCP server by using the `mcp` transport instead of `stdio`:

```yaml
mcp:
  port: 3000
  targets:
  - name: remote-mcp
    mcp:
      host: http://localhost:3005/mcp/
```

### Шаг 2: Review the configuration {#step-2-review-the-configuration}

Inspect the file to see how the simplified `mcp` field defines the port and targets.

```sh
cat config.yaml
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

{{< reuse "agw-docs/snippets/example-basic-mcp.md" >}}

### Шаг 3: Запустите agentgateway {#step-3-start-agentgateway}

Запустите agentgateway с файлом конфигурации.

```sh
agentgateway -f config.yaml
```

Пример вывода:

```
info  state_manager  loaded config from File("config.yaml")
info  app            serving UI at http://localhost:15000/ui
info  proxy::gateway started bind  bind="bind/3000"
```

### Шаг 4: Explore the UI {#step-4-explore-the-ui}

Open the [agentgateway UI on the default port 15000](http://localhost:15000/ui) in your browser.

- **Port**: Review the listening port (3000).
- **Targets**: Review the MCP target (`server-everything`).
- **Policies**: Review configured policies.

You can change the target and port configurations in the UI. Any updates you make apply immediately without restarting agentgateway.

{{< reuse-image src="img/1.2-earlier/agentgateway-ui-home.png" alt="Earlier agentgateway UI Overview page with port bind, listener, route, and backend counts" >}}

### Шаг 5: Connect and list tools in the Playground {#step-5-connect-and-list-tools-in-the-playground}

1. Go to the [Playground](http://localhost:15000/ui/mcp/playground/).
2. In the **Testing** card, check the **Connection** URL (such as `http://localhost:3000/`) and click **Connect**. The UI connects to the MCP target and lists its tools.
3. Confirm that **Available Tools** shows tools from the server, such as `echo` or various `get` commands.

{{< reuse-image src="img/1.2-earlier/ui-playground-tools.png" alt="Earlier agentgateway UI Playground page with a connected MCP route and a list of available tools" >}}

### Шаг 6: Run a tool {#step-6-run-a-tool}

1. In **Available Tools**, select the `echo` tool.
2. In the **Message** field, enter a string, such as `This is my first agentgateway setup`.
3. Click **Run Tool**.
4. Check the **Response** card for the echoed message.

{{< reuse-image src="img/1.2-earlier/ui-playground-tool-echo.png" alt="Earlier agentgateway UI Playground page with the echo tool selected and its JSON response" >}}

{{% /steps %}}
{{< /version >}}

{{< version exclude-if="1.2.x,1.1.x,1.0.x" >}}
{{% steps %}}

### Шаг 1: Запустите тестовый сервер MCP {#step-1-start-the-mcp-test-server}

Запустите открытый тестовый сервер MCP `server-everything` с транспортом Streamable HTTP.

```sh
PORT=3005 npx -y @modelcontextprotocol/server-everything streamableHttp
```

### Шаг 2: Настройте agentgateway {#step-2-start-agentgateway}

<span id="step-3-enable-mcp"></span><span id="step-4-add-the-mcp-server"></span>

Добавьте сервер MCP через веб-интерфейс или укажите его в файле конфигурации.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
Поскольку вы добавите сервер MCP через веб-интерфейс, запустите agentgateway без файла конфигурации. При запуске без указания конфигурации `agentgateway` создаёт базовый файл `~/.config/agentgateway/config.yaml` и автоматически использует его.

1. Запустите agentgateway.

   ```sh
   agentgateway
   ```

   Пример вывода:

   ```
   info  app  serving UI at http://localhost:4000/ui
   ```

2. Откройте [веб-интерфейс agentgateway](http://localhost:4000/ui/). При первом запуске веб-интерфейса откроется мастер **Welcome to Agentgateway**. Нажмите **Enable MCP**, затем **Continue**. Если вы уже сделали это, переходите к следующему шагу.

   {{< reuse-image-light src="img/ui-welcome-wizard.png" alt="Диалог Welcome to Agentgateway с переключателями Enable LLM, Enable MCP и Traffic enabled и кнопкой Continue" >}}
   {{< reuse-image-dark srcDark="img/ui-welcome-wizard-dark.png" alt="Диалог Welcome to Agentgateway с переключателями Enable LLM, Enable MCP и Traffic enabled и кнопкой Continue" >}}

   Откроется главная страница **Gateway Overview** с включённой строкой **MCP**.

3. Добавьте сервер MCP.
   1. В разделе **MCP** меню навигации нажмите **Servers**, затем **Add server**.
   2. В поле **Server name** введите `server-everything`.
   3. Оставьте транспорт **Streamable HTTP**. В поле **URL** введите `http://localhost:3005/mcp`.
   4. Нажмите **Save server**.

   {{< reuse-image-light src="img/ui-mcp-add-server.png" alt="Панель добавления сервера MCP с именем server-everything, транспортом Streamable HTTP и URL http://localhost:3005/mcp" >}}
   {{< reuse-image-dark srcDark="img/ui-mcp-add-server-dark.png" alt="Панель добавления сервера MCP с именем server-everything, транспортом Streamable HTTP и URL http://localhost:3005/mcp" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Создайте файл конфигурации с сервером MCP в качестве назначения. Эта конфигурация также размещает веб-интерфейс на том же шлюзе, чтобы на следующем шаге вы могли использовать площадку тестирования.

   ```yaml
   cat > config.yaml << 'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 4000
   mcp:
     targets:
     - name: server-everything
       mcp:
         host: http://localhost:3005/mcp
   ui: {}
   EOF
   ```

2. Запустите agentgateway с файлом конфигурации.

   ```sh
   agentgateway -f config.yaml
   ```

   Пример вывода:

   ```
   info  app  serving UI at http://localhost:4000/ui
   ```
{{% /tab %}}
{{< /tabs >}}

### Шаг 3: Опробуйте инструмент {#step-5-try-a-tool-in-the-playground}

Опробуйте инструмент на площадке тестирования в веб-интерфейсе или с помощью curl. Оба способа работают одинаково, независимо от того, добавлен сервер MCP через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Площадка тестирования" %}}

1. В [веб-интерфейсе agentgateway](http://localhost:4000/ui/) нажмите **Tool Playground** в разделе **MCP**.
2. Если появится уведомление **Browser access is not allowed**, нажмите **Apply CORS**, чтобы площадка тестирования могла обращаться к слушателю MCP из веб-интерфейса.
3. Нажмите **Initialize**, чтобы открыть сеанс MCP. Площадка тестирования покажет инструменты сервера, например `echo` и различные команды `get`.

   {{< reuse-image-light src="img/ui-playground-tools.png" alt="Площадка тестирования MCP с выбранным инструментом echo и списком из 13 обнаруженных инструментов на панели Result" >}}
   {{< reuse-image-dark srcDark="img/ui-playground-tools-dark.png" alt="Площадка тестирования MCP с выбранным инструментом echo и списком из 13 обнаруженных инструментов на панели Result" >}}

4. В раскрывающемся списке **Tool** выберите инструмент `echo`.
5. В поле **Message** введите строку, например `This is my first agentgateway setup`, и нажмите **Call tool**.
6. Убедитесь, что карточка **Result** показывает ответ `HTTP 200` с повтором вашего сообщения.

   {{< reuse-image-light src="img/ui-playground-tool-echo.png" alt="Площадка тестирования MCP с выбранным инструментом echo, введённым сообщением и результатом Echo: This is my first agentgateway setup." >}}
   {{< reuse-image-dark srcDark="img/ui-playground-tool-echo-dark.png" alt="Площадка тестирования MCP с выбранным инструментом echo, введённым сообщением и результатом Echo: This is my first agentgateway setup." >}}
{{% /tab %}}
{{% tab name="curl" %}}
Отправьте запросы MCP шлюзу с помощью curl. Транспорт Streamable HTTP использует сообщения JSON-RPC в запросах `POST`. Каждый запрос требует заголовка `Accept: application/json, text/event-stream`. После инициализации сеанса каждый запрос также должен содержать заголовок `mcp-session-id`, возвращённый agentgateway.

1. Инициализируйте сеанс MCP и сохраните его идентификатор из заголовка ответа `mcp-session-id`. Затем отправьте сообщение `notifications/initialized`, чтобы завершить согласование соединения.

   ```sh
   export MCP_SESSION_ID=$(curl -s -D - http://localhost:4000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1.0.0"}}}' \
     | grep -i "mcp-session-id:" | sed 's/.*: //' | tr -d '\r')
   curl -s http://localhost:4000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "mcp-session-id: $MCP_SESSION_ID" \
     -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'
   ```

2. Получите список инструментов сервера. Команда `grep` выводит из ответа только имена инструментов.

   ```sh
   curl -s http://localhost:4000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "mcp-session-id: $MCP_SESSION_ID" \
     -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
     | grep -o '"name":"[^"]*"'
   ```

   Пример вывода:

   ```
   "name":"echo"
   "name":"get-annotated-message"
   "name":"get-env"
   "name":"get-resource-links"
   "name":"get-resource-reference"
   "name":"get-structured-content"
   "name":"get-sum"
   ...
   ```

3. Вызовите инструмент `echo` с сообщением `This is my first agentgateway setup`.

   ```sh
   curl -s http://localhost:4000/mcp \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -H "mcp-session-id: $MCP_SESSION_ID" \
     -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"echo","arguments":{"message":"This is my first agentgateway setup"}}}'
   ```

4. Убедитесь, что ответ повторяет ваше сообщение.

   ```
   event: message
   data: {"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"Echo: This is my first agentgateway setup"}]}}
   ```
{{% /tab %}}
{{< /tabs >}}

{{% /steps %}}
{{< /version >}}


## Дальнейшие действия {#next-steps}

Дополнительные руководства по работе с серверами MCP через agentgateway:

{{< cards >}}
  {{< card path="/integrations/mcp/servers/stdio" title="stdio" subtitle="Подключитесь к серверу MCP через stdio." >}}
  {{< card path="/integrations/mcp/servers/virtual" title="Виртуальный MCP" subtitle="Объедините несколько серверов MCP." >}}
  {{< card path="/documentation/mcp/mcp-authn" title="Аутентификация MCP" subtitle="Настройте защиту серверов MCP с помощью OAuth 2.0." >}}
{{< /cards >}}
