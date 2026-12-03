---
title: Виртуальные модели
weight: 47
description: Настройте виртуальные модели с весовой, условной, внешней маршрутизацией и переключением при отказе в упрощённом режиме LLM.
---

Виртуальные модели позволяют предоставить клиентам одно имя и направлять запросы одной или нескольким внутренним целевым моделям.

Определите виртуальную точку входа в `llm.virtualModels[]`, а конкретные модели бэкендов — в `llm.models[]`.

Чтобы узнать, какая модель обслужила запрос, проверьте журнал доступа или спан трассировки. Атрибут `agw.ai.original_model` содержит виртуальное имя от клиента, а `gen_ai.request.model` — модель, отправленную выбранным назначением провайдеру. Подробнее см. [Атрибуты генеративного ИИ]({{< link-hextra path="/documentation/observability/traces/attribute-reference/#generative-ai-attributes-llm" >}}).

{{< reuse "agw-docs/snippets/model-exposure-patterns-tip.md" >}}

## Публичные и внутренние модели {#public-and-internal-models}

Поле `llm.models[].visibility` определяет, доступна ли модель клиентам напрямую или только как внутреннее назначение.

- `public`: Клиенты могут запрашивать модель напрямую; она также может быть назначением виртуальной модели.
- `internal`: Модель используется как внутреннее назначение маршрутизации и недоступна клиентам напрямую.

В панели модели нет поля `visibility`. Откройте модель, нажмите значок **Raw** (`<>`) в заголовке и добавьте `visibility` в YAML. При изменении модели через форму веб-интерфейс сохраняет её прежнее значение `visibility`.

## Режимы выбора маршрута {#route-selection-modes}

Каждая виртуальная модель задаёт стратегию в `routing`.


Цели взвешенной, условной маршрутизации и маршрутизации с внешними вызовами могут ссылаться на конкретные записи `llm.models[]` или на другие виртуальные модели. Цели резервирования должны ссылаться на конкретные записи `llm.models[]`. Виртуальная модель, используемая как цель, также должна иметь признак `public`, чтобы клиенты могли запрашивать её непосредственно.

Виртуальные модели можно вкладывать до четырёх уровней. При загрузке конфигурации agentgateway отклоняет циклические ссылки. Если при обработке запроса превышается предел вложенности, agentgateway возвращает `404` с кодом ошибки `virtual_model_not_resolved`.

В `/v1/models` виртуальные модели со взвешенной и условной маршрутизацией или резервированием объединяют метаданные своих целей. См. [«API Models»]({{< link-hextra path="/documentation/llm/api-types/models/" >}}). У вложенной виртуальной модели нет метаданных, поэтому общие списки целей родительской модели, например `preferred_endpoints`, оказываются пустыми. При маршрутизации с внешним вызовом цель выбирается для каждого запроса, поэтому `/v1/models` не может извлечь метаданные целей.

При взвешенной и условной маршрутизации, а также при внешнем вызове действует настройка `passthrough` выбранной целевой модели. Если она задана, она имеет приоритет перед определением конечной точки. Например, запрос `/v1/chat/completions` передаётся провайдеру без преобразования. При резервировании обработка определяется путём запроса, а `passthrough` целевых моделей не действует. См. [«Сквозная передача и определение конечной точки»]({{< link-hextra path="/documentation/configuration/traffic-management/llm/#llm-passthrough-precedence" >}}).

### Весовая маршрутизация {#weighted-routing}

Используйте `routing.weighted.targets` для распределения трафика по назначениям с весами `weight`.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Запустите agentgateway с целевыми моделями. Панель модели не содержит `visibility`, поэтому поле задаётся этой конфигурацией.

   ```sh
   cat <<'EOF' > config.yaml
   llm:
     models:
     - name: gpt-4o-public
       visibility: public
       provider: openAI
       params:
         model: gpt-4o
         apiKey: "$OPENAI_API_KEY"
     - name: gpt-4o-primary
       visibility: internal
       provider: openAI
       params:
         model: gpt-4o
         apiKey: "$OPENAI_API_KEY"
     - name: gpt-4o-fallback
       visibility: internal
       provider: openAI
       params:
         model: gpt-4o-mini
         apiKey: "$OPENAI_API_KEY"
   EOF
   agentgateway -f config.yaml
   ```

2. Откройте **LLM** > **Models** в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add virtual model**.
3. Введите `smart` в поле **Virtual model name**.
4. В поле **Routing strategy** оставьте **Weighted**.
5. Настройте назначения в разделе **Weighted targets**.
   1. В добавленной строке назначения выберите `gpt-4o-primary` в **Model** и введите `90` в **Weight**.
   2. Нажмите **Add target**. В новой строке выберите `gpt-4o-fallback` в **Model** и введите `10` в **Weight**.

   {{< reuse-image src="img/ui-llm-virtual-model-weighted.png" srcDark="img/ui-llm-virtual-model-weighted-dark.png" alt="Панель виртуальной модели smart с весом 90 у gpt-4o-primary и 10 у gpt-4o-fallback" >}}

6. Нажмите **Save virtual model**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
llm:
  models:
  - name: gpt-4o-public
    visibility: public
    provider: openAI
    params:
      model: gpt-4o
      apiKey: "$OPENAI_API_KEY"
  - name: gpt-4o-primary
    visibility: internal
    provider: openAI
    params:
      model: gpt-4o
      apiKey: "$OPENAI_API_KEY"
  - name: gpt-4o-fallback
    visibility: internal
    provider: openAI
    params:
      model: gpt-4o-mini
      apiKey: "$OPENAI_API_KEY"
  virtualModels:
  - name: smart
    routing:
      weighted:
        targets:
        - model: gpt-4o-primary
          weight: 90
        - model: gpt-4o-fallback
          weight: 10
```
{{% /tab %}}
{{< /tabs >}}

### Переключение при отказе {#failover-routing}

Переключение при отказе (автоматический fallback) сохраняет обслуживание при сбое или недоступности основной модели. Настройте `routing.failover.targets` с `priority` у виртуальной модели. При нескольких группах приоритетов agentgateway включает стандартное исключение из активного набора для целевых моделей без собственной политики `health`.

Переключение использует два уровня группировки:

- **Группы приоритетов**: назначения с одинаковым `priority` образуют группу. Меньшие значения предпочтительнее. Например, `0`, `0` и `1` образуют `[[a, b], [c]]`.
- **Внутри группы**: agentgateway балансирует назначения по составной оценке состояния и задержки, предпочитая более здоровые и быстрые.

Трафик переходит к следующей группе только после **исключения** всех назначений текущей. Одного снижения оценки состояния для этого недостаточно.

#### Состояние и исключение из активного набора {#health-vs-eviction}

Настройте состояние у конкретных записей `llm.models[]`, на которые ссылается виртуальная модель, а не у самой виртуальной модели.

| Настройка | Действие |
| -- | -- |
| Без политики `health` | Стандартный классификатор нездоровых ответов охватывает `5xx`, серверные ошибки gRPC (`UNKNOWN`, `DEADLINE_EXCEEDED`, `INTERNAL`, `UNAVAILABLE`, `DATA_LOSS`) и ошибки соединения. При нескольких группах приоритетов один такой ответ исключает конечную точку на `3s`, а каждое повторное исключение длится дольше. Трафик переключается на следующий приоритет. |
| `health` без `eviction` | Задание `health` заменяет стандартное исключение, а не дополняет его. Через `health.unhealthyExpression` можно добавить нездоровые ответы, например `429`. Без блока `eviction` точка исключается, только если длительность задана `backoff` политики повторов или `Retry-After` нездорового ответа. Для сохранения стандартных параметров добавьте `eviction: {}`. |
| `health.eviction` | Переопределяет длительность исключения нездоровой точки и пороги срабатывания. После исключения всех точек группы последующие запросы используют следующий приоритет. |

Для обычного переключения при серверных ошибках или ошибках соединения `health` не нужна. Для классификации ответов ограничения частоты, изменения сроков и порогов исключения добавьте политику состояния с `eviction`.

Полезные поля `health`:

- `unhealthyExpression`: Необязательное выражение CEL; `true` помечает ответ нездоровым. По умолчанию нездоровыми считаются `5xx`, серверные ошибки gRPC и ошибки соединения.
- `eviction.duration`: Базовая длительность исключения точки. Без `duration` agentgateway использует `Retry-After` ответа 429, затем `backoff` политики повторов, затем стандартные `3s`. Повторные исключения используют умножаемую задержку без верхнего предела.
- `eviction.consecutiveFailures`: Число нездоровых ответов до исключения. Если это поле и `healthThreshold` не заданы, достаточно одного ответа.
- `eviction.healthThreshold`: Исключать точку, когда оценка состояния (0.0–1.0) ниже порога. Если заданы оба поля, срабатывание этого порога или `consecutiveFailures` вызывает исключение.
- `eviction.restoreHealth`: Необязательная оценка состояния (0.0–1.0) при возврате точки после исключения.

Переключение определяется исключением назначений из активного набора, а не перенаправлением уже выполняющегося запроса. Запрос, вызвавший исключение, завершается ошибкой, если не настроены повторы, позволяющие следующей попытке выбрать провайдера заново.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Запустите agentgateway с целевыми моделями и их политиками состояния.

   ```sh
   cat <<'EOF' > config.yaml
   llm:
     models:
     - name: claude-primary
       visibility: internal
       provider: anthropic
       params:
         model: claude-sonnet-4-0
         apiKey: "$ANTHROPIC_API_KEY"
       health:
         eviction:
           consecutiveFailures: 1
           duration: 60s
     - name: claude-backup-a
       visibility: internal
       provider: anthropic
       params:
         model: claude-3-5-haiku-20241022
         apiKey: "$ANTHROPIC_API_KEY"
       health:
         eviction:
           consecutiveFailures: 1
           duration: 60s
     - name: claude-backup-b
       visibility: internal
       provider: anthropic
       params:
         model: claude-3-5-haiku-20241022
         apiKey: "$ANTHROPIC_API_KEY"
       health:
         eviction:
           consecutiveFailures: 1
           duration: 60s
   EOF
   agentgateway -f config.yaml
   ```

   Для изменения политики состояния через веб-интерфейс откройте модель и раскройте **Advanced** > **Model policies** > **Health**. Раздел содержит **Unhealthy expression**, **Eviction duration**, **Consecutive failures**, **Health threshold** и **Restore health**.

2. Откройте **LLM** > **Models** и нажмите **Add virtual model**.
3. Введите `resilient` в поле **Virtual model name**.
4. В поле **Routing strategy** выберите **Failover**.
5. В группе **First attempt** выберите `claude-primary` в списке **Model**. Веб-интерфейс записывает эту группу как `priority: 0`.
6. Нажмите **Add fallback group**. В новой группе выберите `claude-backup-a`.
7. В той же группе нажмите **Add target** и выберите `claude-backup-b`. Оба назначения получают `priority: 1`.

   {{< reuse-image src="img/ui-llm-virtual-model-failover.png" srcDark="img/ui-llm-virtual-model-failover-dark.png" alt="Панель виртуальной модели resilient с первой попыткой claude-primary и резервной группой claude-backup-a и claude-backup-b" >}}

8. Нажмите **Save virtual model**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
llm:
  models:
  - name: claude-primary
    visibility: internal
    provider: anthropic
    params:
      model: claude-sonnet-4-0
      apiKey: "$ANTHROPIC_API_KEY"
    health:
      eviction:
        consecutiveFailures: 1
        duration: 60s
  - name: claude-backup-a
    visibility: internal
    provider: anthropic
    params:
      model: claude-3-5-haiku-20241022
      apiKey: "$ANTHROPIC_API_KEY"
    health:
      eviction:
        consecutiveFailures: 1
        duration: 60s
  - name: claude-backup-b
    visibility: internal
    provider: anthropic
    params:
      model: claude-3-5-haiku-20241022
      apiKey: "$ANTHROPIC_API_KEY"
    health:
      eviction:
        consecutiveFailures: 1
        duration: 60s
  virtualModels:
  - name: resilient
    routing:
      failover:
        targets:
        - model: claude-primary
          priority: 0
        - model: claude-backup-a
          priority: 1
        - model: claude-backup-b
          priority: 1
```
{{% /tab %}}
{{< /tabs >}}

В этом примере:

1. Запросы предпочитают `claude-primary` (`priority: 0`).
2. После достижения порогов нездоровым ответом `claude-primary` исключается из активного набора на `duration`.
3. Последующие запросы переключаются на `priority: 1` и балансируются между `claude-backup-a` и `claude-backup-b` по состоянию и задержке.
4. В резервной группе вес деградировавшего назначения снижается. Другое получает больше трафика до восстановления или исключения первого.

### Условная маршрутизация {#conditional-routing}

Используйте `routing.conditional.targets` и выражения `when` для выбора назначений по контексту запроса.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Запустите agentgateway с целевыми моделями.

   ```sh
   cat <<'EOF' > config.yaml
   llm:
     models:
     - name: openai-public
       visibility: public
       provider: openAI
       params:
         model: gpt-4o-mini
         apiKey: "$OPENAI_API_KEY"
     - name: openai-fast
       visibility: internal
       provider: openAI
       params:
         model: gpt-4o-mini
         apiKey: "$OPENAI_API_KEY"
     - name: openai-smart
       visibility: internal
       provider: openAI
       params:
         model: gpt-4o
         apiKey: "$OPENAI_API_KEY"
   EOF
   agentgateway -f config.yaml
   ```

2. Откройте **LLM** > **Models** и нажмите **Add virtual model**.
3. Введите `adaptive` в поле **Virtual model name**.
4. В **Routing strategy** выберите **Conditional**. Веб-интерфейс добавит карточки **Rule 1** и **Fallback**, в каждой — **Condition** и **Target model**.
5. В **Rule 1** замените **Condition** на `request.headers["x-tier"] == "free"` и выберите `openai-fast` в **Target model**.

   {{< reuse-image src="img/ui-llm-virtual-model-conditional.png" srcDark="img/ui-llm-virtual-model-conditional-dark.png" alt="Панель виртуальной модели adaptive с правилом 1, направляющим запросы x-tier free в openai-fast" >}}

6. В карточке **Fallback** введите `request.headers["x-tier"] == "pro"` в **Condition** и выберите `openai-smart` в **Target model**. С условием карточка становится **Rule 2**.

   {{< reuse-image src="img/ui-llm-virtual-model-conditional-rule-2.png" srcDark="img/ui-llm-virtual-model-conditional-rule-2-dark.png" alt="Панель виртуальной модели с правилом 2, направляющим запросы x-tier pro в openai-smart" >}}

7. Нажмите **Save virtual model**.

Чтобы отправлять запросы без совпадений модели по умолчанию, оставьте **Condition** последней карточки пустым. Не задавать условие можно только в последней карточке.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
llm:
  models:
  - name: openai-public
    visibility: public
    provider: openAI
    params:
      model: gpt-4o-mini
      apiKey: "$OPENAI_API_KEY"
  - name: openai-fast
    visibility: internal
    provider: openAI
    params:
      model: gpt-4o-mini
      apiKey: "$OPENAI_API_KEY"
  - name: openai-smart
    visibility: internal
    provider: openAI
    params:
      model: gpt-4o
      apiKey: "$OPENAI_API_KEY"
  virtualModels:
  - name: adaptive
    routing:
      conditional:
        targets:
        - model: openai-fast
          when: request.headers["x-tier"] == "free"
        - model: openai-smart
          when: request.headers["x-tier"] == "pro"
```
{{% /tab %}}
{{< /tabs >}}

### Внешняя маршрутизация {#callout-routing}

Используйте `routing.callout`, чтобы отправлять каждый запрос внешнему HTTP-сервису, выбирающему целевую модель. Это подходит для решений на основе внешней логики, например оценки сложности промпта или состояния сеанса агента.

Каждый запрос к виртуальной модели вызывает запрос `POST` к внешнему сервису, который должен ответить `2xx` с телом JSON. Запрос содержит заголовок `content-type` и только заголовки, заданные в `headers`. Заголовки клиента, например `Authorization` или заголовок сеанса, не пересылаются. Выражения `transformation` читают ответ из переменной CEL `callout`: `callout.body` содержит декодированное тело JSON, а `callout.headers` — заголовки ответа. Выражение `model` выбирает целевую модель. Остальные ключи `transformation` задают поля тела JSON перед отправкой запроса модели.

```yaml
llm:
  models:
  - name: gpt-5.6-luna
    visibility: internal
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
  - name: gpt-5.6-terra
    visibility: internal
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"

  virtualModels:
  - name: auto
    routing:
      callout:
        host: http://127.0.0.1:8000/route
        body: '{"messages": llmRequest.messages}'
        transformation:
          model: callout.body.model
          reasoning_effort: callout.body.reasoning_effort
        failureMode:
          fallback: gpt-5.6-luna
        cache:
          key:
          - request.headers["x-session-id"]
          ttl: 10m
```

В примере клиент запрашивает виртуальную модель `auto`. Внешний сервис `http://127.0.0.1:8000/route` получает сообщения запроса и возвращает, например, `{"model": "gpt-5.6-terra", "reasoning_effort": "medium"}`. Запрос идёт к `gpt-5.6-terra` с `reasoning_effort: medium`. Запросы с тем же `x-session-id` используют первый ответ 10 минут, закрепляя сеанс за одной моделью.

Запрос направляется резервной модели `gpt-5.6-luna` в следующих случаях:

- Внешний сервис недоступен или превышает тайм-аут.
- Статус ответа не `2xx` или тело не является JSON.
- Выражение `model` завершается ошибкой или возвращает не строку.
- Выбранная модель отсутствует в `llm.models[]`.

Резервная модель получает запрос без изменений `transformation`.

Для внешней маршрутизации используйте следующие поля:

| Поле | Описание |
| -- | -- |
| `host` | URL внешнего сервиса, при необходимости с путём, например `https://router.example.com/v1/route`. Схема `https` включает TLS. Без пути запрос идёт в `/`. |
| `backend` | Вместо `host` — бэкенд верхнего списка `backends` в виде `/<name>`, например `/router`. Имя без косой черты, например `router`, вызывает ошибку `service not found` при каждом вызове. |
| `name` и `port` | Вместо `host` — сервис из списка верхнего уровня `services` и вызываемый порт, заданные непосредственно в `callout`. |
| `policies` | Необязательные политики подключения к внешнему сервису, например TLS, аутентификация и тайм-ауты. Стандартный тайм-аут запроса — 10 секунд. |
| `body` | Необязательное выражение CEL, формирующее тело вызова. Строка или байты отправляются как есть, другое значение — как JSON. Без `body` внешний сервис получает исходное тело запроса. |
| `headers` | Необязательное отображение заголовков вызова. Значения — выражения CEL, поэтому строковый литерал требует двух уровней кавычек, например `'"Bearer router-token"'`. Для передачи клиентского заголовка читайте его из запроса: `x-session-id: request.headers["x-session-id"]`. При ошибке выражения, например отсутствии заголовка, заголовок опускается. Ключами могут быть `:path`, `:method` и `:authority`. У назначения `backend` или сервиса нет пути: задайте `":path": '"/v1/route"'` для пути, отличного от `/`. |
| `transformation` | Обязательное сопоставление полей запроса с выражениями CEL, читающими `callout`. Обязательный ключ `model` может выбрать конкретную или виртуальную модель. Если запрос Bedrock, Vertex AI или Gemini передаёт модель в пути URL, `model` меняет этот путь и не добавляется в тело запроса. Другие ключи переопределяют поля тела только в запросах, передающих модель в теле JSON. Если выражение ключа не вычисляется, например в ответе нет поля, поле удаляется из запроса. |
| `failureMode` | Необязательно. Стандартный `failClosed` отклоняет запрос с `503` и кодом `virtual_model_callout_failed`. Задайте `fallback` именем записи `llm.models[]` для отправки резервной модели. Конфигурация отклоняется, если такой модели нет. |
| `cache` | Необязательный кэш внешних ответов. `key` — список выражений CEL, формирующих ключ кэша. При ошибке выражения, например отсутствии заголовка, ответ не кэшируется. `ttl` — длительность вроде `10m` или выражение CEL, читающее `callout` и возвращающее длительность либо временную метку. `maxEntries` ограничивает число ответов. При попадании в кэш `transformation` выполняется над сохранённым ответом. |

Полные примеры с внешним сервисом см. в [`llm-callout-jev`](https://github.com/agentgateway/agentgateway/tree/v1.8.0/examples/llm-callout-jev) и [`llm-callout-switchyard`](https://github.com/agentgateway/agentgateway/tree/v1.8.0/examples/llm-callout-switchyard) репозитория agentgateway.

> [!NOTE]
> Об общих настройках провайдеров в упрощённом режиме см. [Несколько провайдеров LLM]({{< link-hextra path="/integrations/llm/providers/multiple-llms/" >}}).

О просмотре и изменении виртуальных моделей и их назначений на работающем шлюзе из командной строки см. [Управление ресурсами конфигурации с помощью agctl]({{< link-hextra path="/documentation/operations/config-resources/#agctl" >}}).
