---
title: Devin Desktop
weight: 4
description: Подключите Devin Desktop к agentgateway.
aliases:
  - windsurf
---

Настройте Devin Desktop (ранее Windsurf), редактор кода с ИИ от Cognition, для использования agentgateway в качестве сервера MCP.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/prereq-mcp-clients.md" >}}

## Конфигурация {#configuration}

Добавьте agentgateway в конфигурацию MCP Devin Desktop. Создайте или измените `~/.codeium/windsurf/mcp_config.json`. В Windows файл находится по пути `%USERPROFILE%\.codeium\windsurf\mcp_config.json`. Devin Desktop не создаёт его автоматически, поэтому при отсутствии файла создайте его самостоятельно.

```json
{
  "mcpServers": {
    "agentgateway": {
      "serverUrl": "http://localhost:3000/mcp"
    }
  }
}
```

> [!NOTE]
> Для удалённых серверов MCP Devin Desktop использует поле `serverUrl`, а не поле `url`, применяемое некоторыми другими клиентами.

## Аутентификация {#authentication}

При необходимости добавьте заголовки аутентификации:

```json
{
  "mcpServers": {
    "agentgateway": {
      "serverUrl": "http://localhost:3000/mcp",
      "headers": {
        "Authorization": "Bearer your-token-here"
      }
    }
  }
}
```

## Проверка соединения {#verifying-the-connection}

1. Откройте панель Cascade в Devin Desktop.
2. Нажмите значок **MCPs** в правом верхнем углу панели Cascade или откройте **Settings** > **Cascade** > **MCP Servers**, затем обновите список серверов.
3. Убедитесь, что инструменты agentgateway появились в списке доступных инструментов.
