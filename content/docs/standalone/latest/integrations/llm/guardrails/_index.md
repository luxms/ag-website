---
title: Защитные проверки
weight: 30
description: Подключайте agentgateway к внешним сервисам проверки безопасности контента и оценки через Guardrail Webhook API.
---

Agentgateway вызывает вебхук защитной проверки перед отправкой промпта в LLM и перед возвратом ответа клиенту. Вебхук решает, следует ли пропустить, замаскировать или отклонить содержимое. Это позволяет применять правила безопасности и соответствия требованиям через выбранный вами сервис.

В этом разделе описаны сервисы защитных проверок, к которым agentgateway обращается через [Guardrail Webhook API]({{< link-hextra path="/documentation/llm/prompt-guards/webhooks/" >}}). О сервисах с нативной поддержкой, например Azure Content Safety, AWS Bedrock Guardrails и Google Model Armor, см. [Защита промптов]({{< link-hextra path="/documentation/llm/prompt-guards/overview/" >}}).
