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

Добавьте agentgateway в файл конфигурации Claude Desktop.

{{< tabs >}}
{{< tab name="macOS" >}}
Измените `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "agentgateway": {
      "url": "http://localhost:3000/mcp"
    }
  }
}
```
{{< /tab >}}
{{< tab name="Windows" >}}
Измените `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "agentgateway": {
      "url": "http://localhost:3000/mcp"
    }
  }
}
```
{{< /tab >}}
{{< /tabs >}}

## Claude Code CLI

Настройте подключение Claude Code к agentgateway.

```bash
claude mcp add agentgateway --transport http http://localhost:3000/mcp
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

Если agentgateway требует аутентификацию, передайте токен в URL или заголовках.

```json
{
  "mcpServers": {
    "agentgateway": {
      "url": "http://localhost:3000/mcp",
      "headers": {
        "Authorization": "Bearer your-token-here"
      }
    }
  }
}
```
