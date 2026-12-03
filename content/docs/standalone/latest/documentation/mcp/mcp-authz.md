---
title: Авторизация MCP
weight: 40
description: "Управляйте доступом к инструментам и ресурсам MCP с помощью правил авторизации на основе CEL."
---

Авторизация MCP управляет доступом клиента к инструментам, промптам и ресурсам с помощью [выражений CEL]({{< link-hextra path="/reference/cel" >}}), которые вычисляются для вызовов методов MCP, а не для HTTP-запроса.

Справочник политики, включая синтаксис правил, переменные CEL в запросах и журналах доступа, ролевой доступ с утверждениями JWT и правила для отдельных целей, см. в разделе [Авторизация MCP]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}}).

## Связанные материалы {#related}

{{< cards >}}
  {{< card path="/documentation/mcp/mcp-authn" title="Аутентификация MCP" subtitle="Проверяйте токены, чтобы правила авторизации могли использовать утверждения JWT." >}}
  {{< card path="/documentation/mcp/guardrails/about" title="Защитные правила MCP" subtitle="Сравните авторизацию MCP с процессорами защитных правил и условиями целей." >}}
  {{< card path="/documentation/mcp/mcp-target-policies" title="Политики целей MCP" subtitle="Изучите другие политики, применяемые к отдельной цели." >}}
  {{< card path="/documentation/mcp/mcp-observability" title="Наблюдаемость MCP" subtitle="Записывайте вызовы инструментов и их аргументы после завершения запроса." >}}
  {{< card path="/reference/cel" title="Справочник CEL" subtitle="Ознакомьтесь с полным списком поддерживаемых переменных и функций." >}}
  {{< card link="https://learncloudnative.com/blog/2026-08-14-7-practical-mcp-policies-agentgateway" title="7 практических политик MCP" subtitle="Статья сообщества с готовыми примерами авторизации, аутентификации и защитных правил." icon="external-link" >}}
{{< /cards >}}
