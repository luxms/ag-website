---
title: OpenCode
weight: 3
description: Подключите OpenCode к agentgateway.
---

Настройте открытого ИИ-помощника программирования OpenCode для использования agentgateway в качестве сервера MCP.

О маршрутизации запросов OpenCode к LLM через agentgateway см. [Клиент LLM OpenCode]({{< link-hextra path="/integrations/llm/clients/opencode/" >}}).

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/prereq-mcp-clients.md" >}}

## Конфигурация {#configuration}

Добавьте agentgateway в файл конфигурации OpenCode `opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "agentgateway": {
      "type": "remote",
      "url": "http://localhost:3000/mcp"
    }
  }
}
```

## Конфигурация проекта {#project-level-configuration}

Для настройки отдельного проекта создайте `opencode.json` в его корне:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "agentgateway": {
      "type": "remote",
      "url": "http://localhost:3000/mcp"
    }
  }
}
```

## Аутентификация {#authentication}

При необходимости добавьте аутентификацию:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "agentgateway": {
      "type": "remote",
      "url": "http://localhost:3000/mcp",
      "headers": {
        "Authorization": "Bearer your-token-here"
      }
    }
  }
}
```
