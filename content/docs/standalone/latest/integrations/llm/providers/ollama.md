---
title: Ollama
weight: 15
icon: /integrations/providers/bw/ollama.svg
description: Настройте agentgateway для маршрутизации трафика LLM в Ollama для локального инференса моделей.
---

{{< reuse "agw-docs/pages/agentgateway/llm/providers/ollama-standalone.md" >}}

> [!NOTE]
> Локальные провайдеры, например Ollama, обычно работают по HTTP и не требуют `llm.models[].auth` или `llm.models[].tls`. Если конечная точка Ollama использует HTTPS или требует аутентификацию, настройте `llm.models[].tls` и `llm.models[].auth`, как для любого другого провайдера.
