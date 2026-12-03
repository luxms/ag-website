---
title: Миграция с LiteLLM
weight: 11
description: "Преобразуйте конфигурацию прокси LiteLLM в автономную конфигурацию agentgateway и проверьте результаты анализа совместимости."
prev: /configuration/overview
next: /configuration/gateways
---

Мигрируйте с LiteLLM на agentgateway, импортировав существующий файл конфигурации прокси LiteLLM. Средство импорта преобразует поддерживаемые параметры в корректную YAML-конфигурацию agentgateway и сообщает об обработке каждого исходного поля.

Сейчас поддерживаются файлы конфигурации прокси LiteLLM. В будущих релизах та же команда импорта может получить поддержку других исходных шлюзов.

Перенос кода приложения с Python SDK LiteLLM на agentgateway описан в разделе [Миграция с LiteLLM SDK]({{< link-hextra path="/integrations/llm/clients/openai-sdk/#migrate-from-the-litellm-sdk" >}}).

> [!WARNING]
> Импортированная конфигурация может быть корректной, но отличаться по поведению от исходной. Изучите все замечания совместимости и проверьте результат перед промышленным использованием.

Совместимость определяется по отдельным полям, а не по эквивалентности всей конфигурации. Импортируются только [поддерживаемые соответствия LiteLLM](#supported-litellm-mappings) из этого руководства; для остальных полей выдаются замечания. Средство импорта не проверяет значение версии конфигурации и не обрабатывает файлы LiteLLM `include`. Перед импортом объедините включаемые файлы в один входной файл.

## Перед началом {#before-you-begin}

- [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}) с командой `agentgateway import`.
- Найдите нужный файл конфигурации прокси LiteLLM. Он должен содержать минимум одну запись `model_list`.
- Предоставьте agentgateway переменные среды, на которые ссылается конфигурация LiteLLM. Импорт сохраняет ссылки на переменные, не копируя значения секретов в результат.

## Импорт конфигурации LiteLLM {#import-a-litellm-configuration}

1. Сохраните исходную конфигурацию LiteLLM в файл, например `litellm.yaml`. Следующий пример задаёт общие учётные данные для двух моделей.

   ```yaml
   credential_list:
   - credential_name: shared-openai
     credential_info:
       provider: openai
     credential_values:
       api_key: os.environ/OPENAI_API_KEY
       api_base: https://api.openai.example/v1
   model_list:
   - model_name: chat
     litellm_params:
       model: openai/gpt-4o
       litellm_credential_name: shared-openai
   - model_name: summarize
     litellm_params:
       model: openai/gpt-4o-mini
       litellm_credential_name: shared-openai
       temperature: 0.2
   ```

2. Запустите импорт и сохраните созданную конфигурацию agentgateway в новый файл.

   ```sh
   agentgateway import \
     --from litellm \
     --file litellm.yaml \
     --output config.yaml
   ```

   Команда выводит замечания совместимости в stderr, а подтверждение пути результата — в stdout.

   Пример вывода:

   ```text
   exact: model_list[0]: Imported model deployment for chat
   exact: credential_list[0]: Imported supported values from LiteLLM credential "shared-openai"
   exact: model_list[0].litellm_params.litellm_credential_name: Mapped LiteLLM credential "shared-openai" to reusable agentgateway provider "imported/litellm/shared-openai"
   exact: model_list[1]: Imported model deployment for summarize
   exact: model_list[1].litellm_params.litellm_credential_name: Mapped LiteLLM credential "shared-openai" to reusable agentgateway provider "imported/litellm/shared-openai"
   Imported litellm config: config.yaml
   ```

3. Проверьте созданную конфигурацию. Для предыдущего примера импорт создаёт одного многократно используемого провайдера и ссылки на него из обеих моделей.

   ```yaml
   config:
     database:
       url: sqlite://data.db
   gateways:
     default:
       port: 4000
   ui:
     gateways: default
   llm:
     gateways: default
     models:
     - name: chat
       provider:
         reference: imported/litellm/shared-openai
       params:
         model: gpt-4o
     - name: summarize
       provider:
         reference: imported/litellm/shared-openai
       params:
         model: gpt-4o-mini
       defaults:
         temperature: 0.2
     providers:
     - name: imported/litellm/shared-openai
       provider: openAI
       params:
         baseUrl: https://api.openai.example/v1
         apiKey: $OPENAI_API_KEY
   ```

4. Задайте все переменные среды, используемые созданной конфигурацией.

   ```sh
   export OPENAI_API_KEY=<your-api-key>
   ```

5. Проверьте созданную конфигурацию штатным загрузчиком agentgateway.

   ```sh
   agentgateway -f config.yaml --validate-only
   ```

6. Проверьте импортированные маршруты и модели в тестовой среде, затем запустите agentgateway с созданным файлом.

   ```sh
   agentgateway -f config.yaml
   ```

## Чтение замечаний совместимости {#read-compatibility-findings}

Для каждого обработанного или намеренно не перенесённого поля выдаётся один из следующих статусов. Замечание содержит путь соответствующего поля исходной конфигурации.

| Статус | Значение | Действие |
| -- | -- | -- |
| `exact` | Параметр преобразован без известных смысловых различий. | Проверьте полученное значение. |
| `approximate` | Выбрано наиболее близкое поведение agentgateway, но семантика отличается. | Проверьте поведение и при необходимости скорректируйте конфигурацию. |
| `manual` | Параметр требует проверки или ручной миграции и преобразован не полностью. | Воссоздайте настройку вручную, если в agentgateway есть аналог. |
| `unsupported` | Параметр нельзя безопасно представить, поэтому он не перенесён. | Уберите зависимость от параметра или выберите другую конфигурацию agentgateway. |

Неизвестные или необработанные исходные поля не отбрасываются молча: о них сообщается. Сохраняйте замечания вместе с материалами миграции для учёта всех исходных настроек.

### Проверка неточных соответствий {#review-non-exact-findings}

Например, добавьте следующие поля в исходную конфигурацию предыдущего раздела, чтобы увидеть сообщения о настройках, требующих проверки.

```yaml
router_settings:
  routing_strategy: simple-shuffle
general_settings:
  master_key: os.environ/LITELLM_MASTER_KEY
custom_section:
  enabled: true
```

Кроме `exact` для импортированных моделей и учётных данных, выводятся следующие замечания.

```text
approximate: router_settings.routing_strategy: Approximated LiteLLM simple-shuffle with generated agentgateway routing; RPM is used only by weighted routes
manual: general_settings.master_key: Requires manual review and was not emitted
unsupported: custom_section: Unrecognized LiteLLM top-level field was not emitted
```

## Поддерживаемые соответствия LiteLLM {#supported-litellm-mappings}

Сейчас импорт обрабатывает следующие распространённые файловые настройки LiteLLM.

| Конфигурация LiteLLM | Результат в agentgateway |
| -- | -- |
| Распространённые префиксы провайдеров | Встроенная поддержка OpenAI, Azure OpenAI, Azure AI Foundry, Anthropic, Bedrock, Gemini, Vertex AI, Ollama, Cohere, Hugging Face, Groq, Mistral, OpenRouter, Together AI, xAI, DeepInfra, DeepSeek, Fireworks, Perplexity, Nebius Token Factory и CoreWeave Serverless Inference |
| `model_name` и `litellm_params.model` | Публичные имена моделей и имена вышестоящих моделей у провайдера |
| Несколько развёртываний с одинаковым `model_name` | Внутренние модели за созданной виртуальной моделью |
| `credential_list` и `litellm_credential_name` | Многократно используемые провайдеры, если учётные данные можно безопасно разделить; иначе поддерживаемые значения задаются непосредственно |
| `api_key`, базовые URL API, версии Azure API, регионы AWS и параметры проекта или расположения Vertex | Соответствующие параметры провайдера с сохранением ссылок на переменные среды |
| `litellm_params.organization` | `requestHeaders.set.openai-organization` для OpenAI и совместимых моделей; ссылки на переменные среды сохраняются |
| Фиксированные строковые значения `litellm_params.extra_headers` | `requestHeaders.set` модели или общего провайдера; значения модели переопределяют общие учётные данные |
| `rpm` | Относительные веса создаваемых взвешенных маршрутов, если это допускает стратегия маршрутизации |
| Обычные `fallbacks` | Резервные цели с приоритетами |
| `default_fallbacks` в `router_settings` или `litellm_settings` | Резервные цели с приоритетами для каждой модели без собственной записи `fallbacks`. Подробнее см. [Импорт резервных вариантов](#fallbacks). |
| `router_settings.allowed_fails` и `router_settings.cooldown_time` | `health.eviction.consecutiveFailures` и `health.eviction.duration` каждой импортированной модели. Оба соответствия — `approximate`. Подробнее см. [Импорт периодов исключения](#cooldowns). |
| `router_settings.disable_cooldowns: true` | Без политики `health` |
| `router_settings.max_fallbacks` | Ограничение глубины цепочек переключения, создаваемых `default_fallbacks`. `0` отключает все резервные варианты. Без `default_fallbacks` любое другое значение отмечается как `manual`. |
| Маршрутизация `simple-shuffle` | Созданная маршрутизация с замечанием `approximate` из-за различий семантики |
| Публичные имена моделей с символами подстановки | Точное `*`, префиксные шаблоны вроде `gpt-*` и суффиксные вроде `*-preview` |
| `litellm_settings.cache` и `litellm_settings.cache_params`, а также настройки кэша и Redis в `router_settings` | Не преобразуются. Для каждой настройки импорт формирует результат `manual` с пояснением, что настроить вручную, например хранилище кэша, подключение, TTL или пространство имён. Параметры Redis для маршрутизации отмечаются отдельно, поскольку LiteLLM также использует их для общего состояния маршрутизации. Неизвестные ключи `cache_params` получают отметку `unsupported`. |

При тождественных соответствиях, например публичной модели `*` с целью `openai/*`, agentgateway сохраняет запрошенную клиентом модель, не отправляя провайдеру буквальный символ подстановки.

Импорт не создаёт шаблоны с символом подстановки в середине, несколькими такими символами или преобразования между разными публичными и вышестоящими шаблонами. Они отмечаются как `unsupported`, поскольку их нельзя безопасно представить.

## Импорт резервных вариантов {#fallbacks}

Импорт преобразует резервные варианты LiteLLM в переключение по приоритетам в созданной виртуальной модели. Обычный `fallbacks` содержит резервные модели одной модели. `default_fallbacks` задаёт их для всех моделей без собственного `fallbacks`. Оба параметра читаются из `router_settings`, а при отсутствии — из `litellm_settings`.

1. Сохраните конфигурацию LiteLLM в файл, например `litellm-fallbacks.yaml`. Следующий пример содержит три модели и два резервных варианта по умолчанию.

   ```yaml
   model_list:
   - model_name: chat
     litellm_params:
       model: openai/gpt-4o
       api_key: os.environ/OPENAI_API_KEY
   - model_name: backup
     litellm_params:
       model: anthropic/claude-haiku-4-5
       api_key: os.environ/ANTHROPIC_API_KEY
   - model_name: spare
     litellm_params:
       model: openai/gpt-4o-mini
       api_key: os.environ/OPENAI_API_KEY
   router_settings:
     default_fallbacks: [backup, spare]
   ```

2. Запустите импорт. Чтобы сохранить `config.yaml` предыдущего раздела, запишите результат в другой файл.

   ```sh
   agentgateway import \
     --from litellm \
     --file litellm-fallbacks.yaml \
     --output fallbacks-config.yaml
   ```

   Пример вывода:

   ```text
   exact: model_list[0]: Imported model deployment for chat
   exact: model_list[1]: Imported model deployment for backup
   exact: model_list[2]: Imported model deployment for spare
   approximate: router_settings.default_fallbacks: Flattened LiteLLM fallback recursion (per-hop explicit fallbacks, default_fallbacks at hops without one, attempted models skipped) into static priority-ordered failover targets
   manual: router_settings.default_fallbacks: LiteLLM serves unknown model names via the first default fallback "backup"; agentgateway returns 404 for unmatched model names because wildcard matching applies only to concrete llm.models entries; add a "*" model manually if unknown names must be served
   Imported litellm config: fallbacks-config.yaml
   ```

3. Проверьте результат. Список `llm.models` содержит внутреннюю модель для каждого развёртывания, например `imported/litellm/chat/1`. В `llm.virtualModels` каждому публичному имени соответствует виртуальная модель с цепочкой целей по приоритету. Сначала проверяется меньшее значение `priority`. Следующий фрагмент показывает только `llm.virtualModels`.

   ```yaml
   llm:
     virtualModels:
     - name: chat
       routing:
         failover:
           targets:
           - model: imported/litellm/chat/1
             priority: 0
           - model: imported/litellm/backup/1
             priority: 1
           - model: imported/litellm/spare/1
             priority: 2
     - name: backup
       routing:
         failover:
           targets:
           - model: imported/litellm/backup/1
             priority: 0
           - model: imported/litellm/spare/1
             priority: 1
     - name: spare
       routing:
         failover:
           targets:
           - model: imported/litellm/spare/1
             priority: 0
           - model: imported/litellm/backup/1
             priority: 1
   ```

### Построение цепочки переключения {#failover-chain}

LiteLLM выбирает резервный вариант при каждом неудачном запросе. Agentgateway использует фиксированный список, поэтому импорт сводит резервные варианты LiteLLM в одну цепочку для каждой модели.

* Для каждой модели цепочки используется её собственный `fallbacks`, если он есть, иначе — `default_fallbacks`. Например, при `fallbacks: [{chat: [backup]}]` и `default_fallbacks: [backup, spare]` цепочка `chat` состоит из `chat`, `backup`, затем `spare`. У `backup` нет `fallbacks`, поэтому после неё применяется список по умолчанию.
* Уже присутствующие модели пропускаются, поэтому модель никогда не служит собственным резервом. Модель без других моделей в цепочке остаётся обычной, а не виртуальной.
* При заданном `default_fallbacks` поле `router_settings.max_fallbacks` ограничивает глубину обхода резервов резервных моделей, как в LiteLLM. Оно не сокращает список самой модели. По умолчанию `5`. Значение `max_fallbacks: 0` отключает резервирование, поэтому импорт не создаёт переключение даже для обычных `fallbacks`.

Agentgateway переносит трафик на следующий приоритет после исключения сбойной цели из активного набора. Неудачный запрос не повторяется на следующей цели, поэтому клиент получает ошибку. Подробнее см. [Маршрутизация с переключением на резерв]({{< link-hextra path="/documentation/llm/virtual-models/#failover-routing" >}}).

### Проверка замечаний резервирования {#fallback-findings}

Проверьте следующие замечания резервирования.

| Замечание | Действие |
| -- | -- |
| `approximate` для `default_fallbacks` | Проверьте цепочки переключения: фиксированный список не полностью повторяет поведение LiteLLM. |
| `manual` о неизвестных именах моделей | LiteLLM направляет запрос неизвестной модели первому резерву по умолчанию. Agentgateway возвращает `404` с `model_not_found`. Для неизвестных имён добавьте модель `*`. |
| `manual` о модели с подстановкой | Импорт не может добавить резервы по умолчанию к модели с подстановкой: переключение требует виртуальной модели, а её имя сопоставляется точно. Настройте резервирование такого трафика вручную. |
| `manual` для `context_window_fallbacks` или `content_policy_fallbacks` | Эти резервы действуют только для определённых ошибок и не преобразуются. Настройте аналогичное поведение вручную. |
| `manual` для `litellm_settings.default_fallbacks` | Оба раздела задают `default_fallbacks`. Используется значение `router_settings`. |
| `manual` для `max_fallbacks` с "No automatic mapping is available" | Задано ненулевое `max_fallbacks`, но нет `default_fallbacks`. Без него цепочка содержит только собственную запись `fallbacks` модели, и ограничивать глубину нечего. Проверьте созданные цепочки. |
| `manual` для `max_fallbacks` с "must be a non-negative integer" | Значение не является неотрицательным целым числом, поэтому используется `5` по умолчанию. |


## Импорт периодов исключения {#cooldowns}

LiteLLM временно исключает развёртывание после более чем `allowed_fails` сбоев за минуту на `cooldown_time` секунд. Импорт преобразует эти настройки маршрутизатора в политику исключения по состоянию для каждой модели.

* `allowed_fails` преобразуется в `health.eviction.consecutiveFailures`, равное `allowed_fails` плюс один. LiteLLM исключает развёртывание после следующего сбоя сверх разрешённых, поэтому дополнительный сбой сохраняет порог.
* `cooldown_time` преобразуется в `health.eviction.duration`.

Эти два параметра преобразуются только совместно. Если задан один, политика состояния не создаётся и выдаётся `manual`.

1. Сохраните конфигурацию LiteLLM в файл, например `litellm-cooldowns.yaml`. Следующий пример разрешает три сбоя и задаёт исключение на 60 секунд.

   ```yaml
   model_list:
   - model_name: chat
     litellm_params:
       model: openai/gpt-4o
       api_key: os.environ/OPENAI_API_KEY
   - model_name: chat
     litellm_params:
       model: openai/gpt-4o-mini
       api_key: os.environ/OPENAI_API_KEY
   router_settings:
     allowed_fails: 3
     cooldown_time: 60
   ```

2. Запустите импорт.

   ```sh
   agentgateway import \
     --from litellm \
     --file litellm-cooldowns.yaml \
     --output cooldowns-config.yaml
   ```

   Пример вывода:

   ```text
   exact: model_list[0]: Imported model deployment for chat
   exact: model_list[1]: Imported model deployment for chat
   approximate: router_settings.allowed_fails: Mapped LiteLLM allowed_fails + 1 to the model health eviction consecutiveFailures threshold; agentgateway counts consecutive failures rather than failures within a window
   approximate: router_settings.cooldown_time: Mapped LiteLLM cooldown_time to the model health eviction duration
   Imported litellm config: cooldowns-config.yaml
   ```

3. Проверьте результат. Каждая модель списка `llm.models` получает одинаковую политику `health`. Следующий фрагмент показывает первую модель.

   ```yaml
   llm:
     models:
     - name: imported/litellm/chat/1
       visibility: internal
       provider: openAI
       params:
         model: gpt-4o
         apiKey: $OPENAI_API_KEY
       health:
         eviction:
           consecutiveFailures: 4
           duration: 60s
   ```

Политика исключения отличается от периода ожидания LiteLLM. Agentgateway считает последовательные сбои, а не сбои за минуту. `duration` задаёт базовое время исключения; повторные исключения одной модели длятся дольше. Подробнее см. [Маршрутизация с переключением на резерв]({{< link-hextra path="/documentation/llm/virtual-models/#failover-routing" >}}).

### Проверка замечаний периодов исключения {#cooldown-findings}

Проверьте следующие замечания периодов исключения.

| Замечание | Действие |
| -- | -- |
| `approximate` для `allowed_fails` и `cooldown_time` | Проверьте исключение: agentgateway считает последовательные сбои вместо сбоев за минуту. |
| `manual` для `allowed_fails` или `cooldown_time` с "requires" | Задан только один параметр, поэтому политика состояния не создана. Задайте оба или добавьте `health` вручную. |
| `manual` для `allowed_fails` и `cooldown_time` с "must be" или "was not mapped because" | Одно значение недопустимо, поэтому политика не создана. `allowed_fails` должно быть неотрицательным целым числом, `cooldown_time` — положительным целым числом секунд. Дробное значение вроде `0.5` недопустимо. Исправьте значение или добавьте `health` вручную. |
| `manual` для `allowed_fails_policy` | Пороги LiteLLM для разных исключений нельзя свести к одному порогу исключения модели. `allowed_fails_policy`, `allowed_fails` и `cooldown_time` не преобразуются. Настройте `health` вручную. |
| `manual` для `model_list[N].litellm_params.cooldown_time` | Период исключения отдельного развёртывания не преобразуется, и общая политика `health` к этой модели не применяется. Задайте её `health` вручную. Ключи `cooldown_time`, `allowed_fails` или `allowed_fails_policy` в `model_info` развёртывания имеют тот же эффект, но замечания для них не выдаются. |
| `exact` для `disable_cooldowns` | Периоды исключения отключены, политика состояния не создана. |
| `manual` для `disable_cooldowns` | Периоды исключения отключены, но импорт создал резервные маршруты. Agentgateway по умолчанию исключает сбойные резервные цели даже без `health`. Проверьте поведение исключения созданных маршрутов. |

## Использование stdin и stdout {#use-stdin-and-stdout}

Укажите `-` как входной файл для чтения конфигурации LiteLLM из stdin. Без `--output` результат записывается в stdout.

```sh
agentgateway import --from litellm --file - < litellm.yaml > config.yaml
```

Замечания совместимости записываются в stderr и не попадают в перенаправленный YAML-файл. Для явного вывода результата в stdout также можно передать `--output -`.

При записи в файл созданный URL SQLite указывает на `data.db` в каталоге результата. При выводе в stdout используется `sqlite://data.db` относительно рабочего каталога agentgateway. Проверьте путь перед запуском шлюза.

Имена заголовков сопоставляются без учёта регистра. Недопустимые имена и значения, неподдерживаемые динамические значения и конфликтующие настройки заголовков выводятся как замечания совместимости. Изучите их перед использованием результата.

## Текущие ограничения {#current-limitations}

Импорт ориентирован на файловую конфигурацию моделей и маршрутизации. Сейчас он не переносит все функции LiteLLM, включая следующие области:

- Рабочее состояние в базе данных: виртуальные ключи, пользователи, команды, история расходов и ротация ключей.
- Политики входящих API-ключей из `master_key` и связанные настройки безопасности.
- Бюджеты, ограничения частоты для пользователей и команд, кэши, обратные вызовы, журналирование, оповещения и другие эксплуатационные настройки.
- Ссылки на менеджеры секретов и расширенные варианты аутентификации отдельных провайдеров.
- Конфигурации в нескольких файлах LiteLLM `include`, если вы предварительно не объединили их в один файл.
- Псевдонимы групп моделей, условные резервы, резервы по умолчанию для моделей с подстановкой, защитные правила, MCP-серверы, пользовательские шаблоны промптов и токенизаторы.
- Стратегии маршрутизации вне описанных в этом руководстве соответствий.
- Пороги исключения для отдельных типов ошибок в `allowed_fails_policy` и настройки исключения отдельных развёртываний. Преобразуются только `allowed_fails` и `cooldown_time` уровня маршрутизатора.

План дальнейшей реализации см. в [задаче развития импорта `agentgateway`](https://github.com/agentgateway/agentgateway/issues/2607). Источником истины считайте замечания совместимости установленного исполняемого файла: возможности импорта расширяются между релизами.
