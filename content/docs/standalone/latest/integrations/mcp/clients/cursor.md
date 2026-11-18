---
title: Cursor
weight: 2
description: Подключите Cursor IDE к agentgateway.
---

Настройте редактор кода с ИИ Cursor для использования agentgateway в качестве сервера MCP.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/prereq-mcp-clients.md" >}}

## Конфигурация {#configuration}

Добавьте agentgateway в настройки MCP Cursor. Создайте или измените `.cursor/mcp.json` в корне проекта:

```json
{
  "mcpServers": {
    "agentgateway": {
      "url": "http://localhost:3000/mcp"
    }
  }
}
```

## Общая конфигурация {#global-configuration}

Для общей настройки всех проектов измените `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "agentgateway": {
      "url": "http://localhost:3000/mcp"
    }
  }
}
```

## Аутентификация {#authentication}

При необходимости добавьте заголовки аутентификации:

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

## Проверка соединения {#verifying-the-connection}

После настройки перезапустите Cursor и убедитесь, что инструменты agentgateway появились в списке инструментов MCP. Для проверки соединения попросите Cursor перечислить доступные инструменты.
