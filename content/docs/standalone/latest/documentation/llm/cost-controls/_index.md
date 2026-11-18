---
title: Контроль расходов
weight: 60
description: Распределяйте, отслеживайте, ограничивайте и оптимизируйте расходы на LLM через agentgateway.
---

Контролируйте расходы на LLM на всех этапах:

- **Распределение**: связывайте использование с командами и ключами с помощью [виртуальных ключей]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}), а затем передавайте значение атрибуции в счёт облачного провайдера с помощью [атрибуции в счетах провайдера]({{< link-hextra path="/documentation/llm/cost-controls/attribution/" >}}).
- **Наблюдение**: рассчитывайте фактическую стоимость каждого запроса в долларах США по [каталогу цен моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}), просматривайте расходы по моделям, провайдерам и пользователям на встроенной [панели расходов]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/" >}}) и отслеживайте их в метриках, журналах и трассировках, как описано в разделе [Наблюдение за трафиком]({{< link-hextra path="/documentation/llm/observability/" >}}).
- **Ограничение**: ограничивайте использование токенов и расходы в долларах с помощью [бюджетов и лимитов расходов]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/" >}}), задавая [бюджет для ключа]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/per-key/" >}}) или [бюджет токенов через ограничение частоты запросов]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/rate-limit/" >}}).
