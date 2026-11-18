---
title: Клиенты
weight: 20
description: Подключайте ИИ-помощников программирования и инструменты к agentgateway.
---

Настройте популярные ИИ-помощники программирования и инструменты для использования agentgateway в качестве сервера MCP.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/prereq-mcp-clients.md" >}}

> [!NOTE]
> **Имена инструментов при объединении назначений**: если бэкенд agentgateway направляет запросы более чем одному назначению [виртуального MCP]({{< link-hextra path="/integrations/mcp/servers/virtual" >}}), agentgateway по умолчанию добавляет имя назначения к имени каждого инструмента и промпта, например `time_get_current_time`. Поэтому при добавлении второго назначения имена инструментов в списке клиента могут измениться. Настройте это поведение полем `prefixMode`; доступные режимы описаны в разделе [Префиксы имён инструментов]({{< link-hextra path="/integrations/mcp/servers/virtual#tool-name-prefixing" >}}).
