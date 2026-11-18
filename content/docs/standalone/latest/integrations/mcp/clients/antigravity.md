---
title: Antigravity IDE
weight: 6
description: Подключите Antigravity IDE к agentgateway.
---

Настройте Antigravity IDE для использования agentgateway в качестве сервера MCP.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/prereq-mcp-clients.md" >}}

## Конфигурация {#configuration}

Добавьте agentgateway в конфигурацию MCP Antigravity IDE. В поле `serverUrl` укажите адрес прокси agentgateway. Для локального развёртывания по умолчанию используется `http://localhost:3000/mcp`:

```json
{
  "mcpServers": {
    "agentgateway": {
      "serverUrl": "http://localhost:3000/mcp"
    }
  }
}
```

## Проверка соединения {#verify-the-connection}

1. Перезапустите Antigravity IDE: закройте приложение и откройте его снова.
2. Убедитесь, что инструменты agentgateway появились в списке инструментов MCP (обычно на панели **MCP** или **Tools**).
3. Выберите инструмент и нажмите **Run** (или аналогичную кнопку). Успешный вызов инструмента подтверждает соединение с agentgateway.
