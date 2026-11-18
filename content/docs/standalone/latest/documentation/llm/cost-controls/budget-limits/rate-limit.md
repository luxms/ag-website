---
title: Бюджеты токенов через ограничение частоты
weight: 20
description: "Ограничьте токены LLM корзиной токенов: отдельно для пользователей через сервер ограничений или для всего шлюза."
---

Ограничьте токены LLM корзиной токенов для пользователя или всего шлюза.

## О бюджетах токенов через ограничение частоты {#about-rate-limit-token-budgets}

Бюджет через ограничение частоты использует корзину токенов вместо фиксированного окна. Каждый пользователь или ключ API расходует собственную корзину, которая пополняется с заданным интервалом. Пока корзина пуста, agentgateway отклоняет запросы пользователя с `429`.

В отличие от [бюджета ключа]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/per-key/" >}}), такой бюджет не требует базы данных и работает в автономном режиме и Kubernetes. Он считает только токены, поэтому ограничение расходов является оценочным, а не точным лимитом в долларах.

> [!NOTE]
> Agentgateway проверяет лимит токенов в два этапа: при запросе и ответе. Провайдер сообщает число токенов генерации только в ответе. Подробнее см. [Ограничения по токенам]({{< link-hextra path="/documentation/configuration/resiliency/rate-limits/#token-based-rate-limits" >}}).
>
> Списываемое число входных токенов включает чтение из кэша промптов и запись в него. Anthropic и Amazon Bedrock исключают кэшированные токены из своих счётчиков. Поэтому запрос с большой долей кэша списывает больше, чем сообщаемое ими число входных токенов. Подробнее см. [Поля использования токенов]({{< link-hextra path="/documentation/llm/observability/#token-usage-fields" >}}).

## Бюджет токенов пользователя {#set-a-per-user-token-budget}

Для отдельного бюджета каждому пользователю используйте `remoteRateLimit` с дескриптором идентичности ключа API. Сервер ограничений хранит пользовательские счётчики. О развёртывании см. [Развёртывание сервера ограничений частоты]({{< link-hextra path="/documentation/configuration/resiliency/rate-limits/#deploy-a-rate-limit-server" >}}). В следующих примерах сервер доступен по адресу `localhost:8081`.

1. Настройте agentgateway на отправку пользовательского дескриптора серверу ограничений. Значение `apiKey.user` берётся из `metadata` ключа API, поэтому каждый пользователь учитывается отдельно. Для подсчёта токенов LLM вместо запросов задайте `type: tokens`.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     policies:
       apiKey:
         mode: strict
         keys:
         - key: sk-alice-abc123def456
           metadata:
             user: alice
         - key: sk-bob-xyz789uvw012
           metadata:
             user: bob
       remoteRateLimit:
         host: localhost:8081
         domain: token-budgets
         descriptors:
         - entries:
           - key: user_id
             value: apiKey.user
           type: tokens
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   ```

2. Настройте на сервере ограничений суточный бюджет токенов для пользователя. Поле `key` соответствует ключу записи дескриптора, отправляемого agentgateway.

   ```yaml
   # ratelimit-config/config.yaml
   domain: token-budgets
   descriptors:
     - key: user_id
       rate_limit:
         unit: day
         requests_per_unit: 100000  # 100,000 tokens per user per day
   ```

При достижении суточного бюджета agentgateway отклоняет дальнейшие запросы пользователя с `429` до пополнения корзины.

## Бюджет токенов шлюза {#set-a-gateway-wide-token-budget}

Если общее состояние между репликами не требуется, используйте `localRateLimit` вместо удалённого сервера. Локальный лимит относится ко всему шлюзу, а не к пользователю, и поддерживает только интервалы `Seconds`, `Minutes` и `Hours`, поэтому суточный бюджет задать нельзя.

```yaml
llm:
  policies:
    localRateLimit:
    - maxTokens: 5000
      tokensPerFill: 5000
      fillInterval: 1h
      type: tokens
```

Полное руководство по локальным ограничениям см. в разделе [Управление виртуальными ключами]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/#configure-token-budgets" >}}).

## Пересчёт бюджета токенов в стоимость {#convert-a-token-budget-to-cost}

Для оценки стоимости бюджета токенов умножьте его на цены провайдера. Например, модель стоит $30 за 1 млн входных токенов и $60 за 1 млн выходных. Бюджет в 100,000 токенов с равным делением входа и выхода стоит примерно $4.50 в день.

```
cost = (50,000 / 1,000,000 x $30) + (50,000 / 1,000,000 x $60)
     = $1.50 + $3.00
     = $4.50 per day
```

Бюджет токенов оценивает расходы, но оценка меняется вместе с ценами и набором моделей. Для прямого ограничения в долларах используйте [бюджет ключа в долларах]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/per-key/" >}}).

## Наблюдение за использованием токенов {#monitor-token-usage}

Для отслеживания израсходованной пользователем части бюджета запрашивайте метрики Prometheus, предоставляемые agentgateway.

```sh
curl http://localhost:15020/metrics
```

Запрашивайте использование токенов по пользователям через `agentgateway_gen_ai_client_token_usage_sum`, а фактическую стоимость — через `agw.ai.usage.cost.total`. О запросах расходов по ключам и учёте стоимости см. [Управление виртуальными ключами]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/#monitor-per-key-spending" >}}) и [Стоимость моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}). Команда `agctl standalone budgets` показывает [бюджеты ключей]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/per-key/" >}}), а не описанные здесь корзины токенов.

> [!WARNING]
> При суммировании токенов не добавляйте типы `input_cache_read` или `input_cache_write` к `input`. Ряд `input` уже включает кэшированные токены, поэтому сложение учитывает их дважды.

## Дальнейшие действия {#whats-next}

- Ограничьте расходы в долларах с помощью [бюджетов ключей в долларах или токенах]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/per-key/" >}}).
- Свяжите использование с командами и ключами через [Управление виртуальными ключами]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}).
- Поля политик ограничений описаны в разделе [Ограничение частоты запросов]({{< link-hextra path="/documentation/configuration/resiliency/rate-limits/" >}}).
