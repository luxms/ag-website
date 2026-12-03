---
title: Claude
weight: 1
description: Подключите Claude Desktop и Claude Code к agentgateway.
---

Настройте приложение Claude Desktop или CLI Claude Code от Anthropic для использования agentgateway в качестве сервера MCP.

> [!NOTE]
> На этой странице описано подключение Claude в качестве **клиента MCP**. О проксировании **трафика LLM** Claude Code (промптов и ответов) через agentgateway см. [руководство по клиенту LLM Claude Code]({{< link-hextra path="/integrations/llm/clients/claude-code" >}}).

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/prereq-mcp-clients.md" >}}

## Claude Desktop

Claude Desktop читает файл `claude_desktop_config.json` для локальных серверов MCP, запускаемых как команда (stdio). Файл не принимает удалённый `url`. Выберите один из следующих способов подключения к agentgateway.

### Вариант 1. Локальный шлюз с mcp-remote {#mcp-remote}

Используйте пакет `mcp-remote` как мост stdio. Claude Desktop запускает `mcp-remote`, который подключается к agentgateway по потоковому HTTP. Этот вариант подходит для шлюза на `localhost` или шлюза с пробросом порта.

1. Установите [Node.js](https://nodejs.org/) версии 18 или новее. Claude Desktop использует `npx` для запуска `mcp-remote`.
2. Откройте файл конфигурации Claude Desktop. В Claude Desktop перейдите в **Settings** > **Developer** > **Edit Config**. Если пункта **Developer** нет, перейдите в **Settings** > **Desktop app**.

   {{< tabs >}}
{{< tab name="macOS" >}}
Файл находится по пути `~/Library/Application Support/Claude/claude_desktop_config.json`.
   {{< /tab >}}
{{< tab name="Windows" >}}
Файл находится по пути `%APPDATA%\Claude\claude_desktop_config.json`.
   {{< /tab >}}
   {{< /tabs >}}

3. Добавьте agentgateway в раздел `mcpServers`.

   ```json
   {
     "mcpServers": {
       "agentgateway": {
         "command": "npx",
         "args": ["-y", "mcp-remote", "http://localhost:3000/mcp"]
       }
     }
   }
   ```

Мост `mcp-remote` допускает незашифрованные URL `http://` для `localhost`. Для любого другого хоста используйте URL `https://` или добавьте `"--allow-http"` в `args`.

4. Полностью завершите работу Claude Desktop и откройте приложение снова. В macOS нажмите `Cmd+Q`. Закрытия окна недостаточно.
5. В новом чате откройте меню инструментов и убедитесь, что в нём есть `agentgateway` и его инструменты.

Если сервер отмечен как неработающий, проверьте журнал `~/Library/Logs/Claude/mcp-server-agentgateway.log` в macOS или журнал в каталоге `%APPDATA%\Claude\logs\` в Windows.

Чтобы отправить токен шлюзу, требующему аутентификацию, см. [«Аутентификация»](#authentication).

### Вариант 2. Шлюз с публичным адресом HTTPS {#custom-connector}

Если шлюз доступен по публичному URL HTTPS, добавьте его как пользовательский коннектор. Claude подключается к коннекторам из облака Anthropic. Поэтому действуют следующие требования.

* URL должен быть доступен из интернета по HTTPS на порту 443. Адрес `localhost` или URL с другим портом не работает.
* Отправка пользовательского заголовка запроса, например токена `Authorization`, доступна не всем организациям. Текущий статус и шаги настройки приведены в документации Claude [по добавлению пользовательских коннекторов](https://claude.com/docs/connectors/custom/add-unlisted) и [началу работы с ними](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).

1. В Claude Desktop перейдите в **Settings** > **Connectors** и нажмите **Add custom connector**.
2. Введите URL MCP, например `https://mcp.example.com/mcp`.
3. Если шлюз использует аутентификацию MCP, выполните вход по OAuth. Иначе выберите **No sign in**.


## Claude Code CLI

Настройте подключение Claude Code к agentgateway.

```bash
claude mcp add --transport http agentgateway http://localhost:3000/mcp
```

Либо добавьте настройки в файл `.mcp.json` проекта.

```json
{
  "mcpServers": {
    "agentgateway": {
      "type": "http",
      "url": "http://localhost:3000/mcp"
    }
  }
}
```

> [!WARNING]
> Транспорт SSE (`/sse`) устарел. Во всех новых конфигурациях используйте транспорт Streamable HTTP (`/mcp`).

## Аутентификация {#authentication}

Если agentgateway требует аутентификацию, отправляйте токен в заголовке `Authorization`. Не добавляйте токен в URL.

{{< tabs >}}
{{< tab name="Claude Code" >}}
Используйте параметр `--header`.

```bash
claude mcp add --transport http agentgateway http://localhost:3000/mcp \
  --header "Authorization: Bearer <token>"
```

Или задайте `headers` в файле проекта `.mcp.json`.

```json
{
  "mcpServers": {
    "agentgateway": {
      "type": "http",
      "url": "http://localhost:3000/mcp",
      "headers": {
        "Authorization": "Bearer <token>"
      }
    }
  }
}
```
{{< /tab >}}
{{< tab name="Claude Desktop" >}}
Передайте заголовок в `mcp-remote` через `--header`. Поместите токен в переменную `env` и укажите ссылку на переменную в значении заголовка. Используйте форму `Authorization:${AUTH_HEADER}` без пробела после двоеточия. Префикс `Bearer ` включается в значение переменной. Так можно избежать проблемы разбора аргументов с пробелами в Claude Desktop на Windows.

```json
{
  "mcpServers": {
    "agentgateway": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "http://localhost:3000/mcp",
        "--header",
        "Authorization:${AUTH_HEADER}"
      ],
      "env": {
        "AUTH_HEADER": "Bearer <token>"
      }
    }
  }
}
```
{{< /tab >}}
{{< /tabs >}}
