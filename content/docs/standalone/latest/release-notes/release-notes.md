---
title: Примечания к выпуску
weight: 20
description: Новые возможности, изменения и исправления в каждом выпуске agentgateway в автономном режиме.
---

Ознакомьтесь с примечаниями к выпускам agentgateway в автономном режиме.

> [!NOTE]
> Подробнее см. [примечания к выпускам в репозитории agentgateway на GitHub](https://github.com/agentgateway/agentgateway/releases).

## ✨ Главное {#v17-highlights}

В выпуске 1.7 agentgateway знает о ваших моделях и трафике больше, чем в предыдущих версиях. Ознакомьтесь с основными нововведениями, затем перейдите к разделу [несовместимых изменений](#v17-breaking-changes).

- **[Метаданные моделей и стоимость уровней обслуживания](#v17-catalog)**: Каталог моделей содержит сведения о контекстном окне, модальностях и возможностях каждой модели и предоставляет их через `/v1/models` и CEL. Стоимость учитывает уровень обслуживания каждого запроса.
- **[Новые API и провайдеры LLM](#v17-llm)**: Agentgateway напрямую поддерживает API OpenAI Decisions и TypeSafe SystemOne, добавляет Perplexity и позволяет виртуальным моделям выбирать целевую модель через ваш собственный сервис маршрутизации.
- **[Расширенные защитные проверки](#v17-guardrails)**: Защитные проверки сторонних поставщиков поддерживают `scope`, результаты инструментов проверяются по умолчанию, а трафик MCP можно фильтровать с помощью CEL.
- **[Сессии агентов и аналитика](#v17-observability)**: Agentgateway автоматически определяет сессии агентов, а новый интерфейс командной строки `agctl standalone` сводит данные о токенах, стоимости, доле попаданий в кэш и задержках по модели, пользователю или любому записанному атрибуту.
- **[OIDC для браузеров и клиентов API](#v17-security)**: Одна политика OIDC может принимать как браузерные сессии, так и ID-токены Bearer.

## 🔥 Несовместимые изменения {#v17-breaking-changes}

Перед обновлением изучите несовместимые изменения. В частности, автономные развёртывания теперь по умолчанию шифруют сессии MCP, защитные проверки промптов по умолчанию проверяют результаты инструментов, а динамические бэкенды больше не могут обращаться к адресам loopback или link-local.

### В автономном режиме сессии MCP по умолчанию шифруются ключом {#v17-session-key}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/4031 -->

Agentgateway позволяет задать ключ сессий MCP, который шифрует их идентификаторы. Управляющий компонент agentgateway для Kubernetes уже генерировал этот ключ. Теперь так же работают и автономные развёртывания.

Если не задан ни `SESSION_KEY`, ни `config.session.key`, agentgateway генерирует ключ. В режиме хранения `file`, используемом по умолчанию, agentgateway записывает ключ в `config.session.key` в файле конфигурации. В режиме `hybrid` ключ сохраняется в базе данных. В режиме `readOnly` или когда agentgateway не может записать файл конфигурации, например в режиме `readonly`, используемом по умолчанию в Helm-чарте, идентификаторы сессий остаются незашифрованными, а agentgateway записывает предупреждение в журнал.

Если agentgateway генерирует ключ во время обновления, сессии MCP, установленные до обновления, отклоняются, и клиенты должны создать новые сессии.

**Необходимые действия**:

* Если файл конфигурации хранится в системе контроля версий, задайте `SESSION_KEY` перед обновлением, чтобы agentgateway не записал секрет в этот файл.
* Если вы устанавливаете Helm-чарт в стандартном режиме `readonly`, задайте `session.secretName`, чтобы шифровать идентификаторы сессий. Подробнее см. [Использование существующего Secret с ключом сессий]({{< link-hextra path="/documentation/setup/install/helm/#helm-session-secret" >}}).
* Чтобы оставить сессии незашифрованными, задайте для `SESSION_KEY` или `config.session.key` значение `disabled`.

Подробнее см. [Ключ сессий]({{< link-hextra path="/integrations/mcp/servers/http/#session-key" >}}).

### Защитные проверки промптов по умолчанию проверяют результаты инструментов {#v17-prompt-guard-scope}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3975 -->

Все защитные проверки промптов запросов, кроме вебхуков, теперь учитывают `scope`, включая `openAIModeration`, `googleModelArmor` и `azureContentSafety`. Область проверки запросов по умолчанию теперь также включает `toolOutput`, поэтому каждая проверка запросов со стандартной областью проверяет и результаты инструментов. Проверки ответов по-прежнему проверяют `messages` по умолчанию.

Это изменение может приводить к новым отклонениям или маскированию. Оно также увеличивает объём содержимого, которое agentgateway отправляет в API защитных проверок сторонних поставщиков.

**Необходимые действия**: Чтобы сохранить поведение версии 1.6, явно задайте область каждой проверки запросов.

```yaml
scope:
- systemPrompt
- messages
```

Проверки через вебхуки не поддерживают `scope`. Они всегда проверяют системный промпт и сообщения. Подробнее см. [Область проверки]({{< link-hextra path="/documentation/llm/prompt-guards/overview/#scope" >}}).

### Обращение к заголовку в CEL возвращает все значения повторяющегося заголовка {#v17-cel-headers}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3778 -->

Обращение в CEL вида `request.headers["x-example"]` теперь возвращает список, если заголовок встречается в запросе более одного раза. Раньше результат зависел от того, мог ли agentgateway внутренне оптимизировать выражение. Одно и то же обращение могло возвращать одно значение в одном выражении и список в другом. Выражения, читающие заголовки, встречающиеся только один раз, не затронуты.

**Необходимые действия**: Проверьте выражения CEL, читающие заголовки запросов, которые клиент может повторить, например в правилах авторизации и преобразованиях. Убедитесь, что выражения обрабатывают значения-списки. Сравнение вида `request.headers["x-role"] == "guest"` возвращает `false` для повторяющегося заголовка, поэтому клиент может обойти запрещающее правило, отправив заголовок дважды. Чтобы прочитать первое значение, используйте `request.headers.raw()["x-role"][0]`. Подробнее см. [Повторяющиеся заголовки запросов]({{< link-hextra path="/reference/cel/variables/#repeated-headers" >}}).

### Динамические бэкенды не могут подключаться к адресам loopback или link-local {#v17-dynamic-loopback}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3889 -->

Динамические бэкенды теперь отклоняют назначения, которые разрешаются в адреса loopback, link-local или неопределённые адреса, например серверы метаданных облачных платформ. Agentgateway проверяет адрес после разрешения DNS и возвращает `503` для отклонённого запроса.

**Необходимые действия**: Если динамический бэкенд должен обращаться к сервису, локальному для шлюза, задайте `config.backend.allowDynamicLoopback: true`. Подробнее см. [Назначения loopback и link-local]({{< link-hextra path="/documentation/configuration/egress-proxy/#loopback-destinations" >}}).

### Ответы с ошибками скрывают внутренние сведения {#v17-error-details}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/2162 -->

Ответы с ошибками, создаваемые agentgateway, теперь содержат общее сообщение вместо внутренней причины ошибки. Это предотвращает раскрытие клиентам внутренних сведений, таких как идентификаторы ключей подписи, пути к файлам и адреса вышестоящих серверов. Коды состояния HTTP не изменились. Поле `error` журнала доступа и трассировки запросов по-прежнему содержат полную причину.

{{< reuse "agw-docs/pages/operations/client-error-messages.md" >}}

**Необходимые действия**: Если клиенты, тесты или оповещения разбирают тела ответов с ошибками или сопоставляют их текст, обновите их для работы с общими сообщениями либо используйте код состояния. Чтобы найти причину ошибки, проверьте журнал доступа. Чтобы возвращать клиентам полные сведения при отладке в доверенной среде, задайте переменной среды `AGENTGATEWAY_UNSAFE_EXPOSE_ERROR_DETAILS` значение `true`. Не используйте эту настройку в рабочей среде. Подробнее см. [Безопасные для клиентов ответы с ошибками]({{< link-hextra path="/documentation/operations/debug/#client-safe-error-responses" >}}).

### Удалено {#v17-removed}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/4072 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4080 -->

- **Предпочтение преобразования Messages в Completions**: Переменная среды `AGENTGATEWAY_MESSAGES_PREFER_COMPLETIONS` удалена, как и планировалось в версии 1.6. Если провайдер поддерживает оба формата, agentgateway всегда преобразует запросы Anthropic Messages в формат OpenAI Responses. Для OpenAI-совместимого сервера, который не реализует `/v1/responses`, настройте провайдер `custom`, объявляющий только формат `completions`. Подробнее см. [Преобразование форматов провайдера]({{< link-hextra path="/documentation/llm/api-types/messages/#provider-format-conversion" >}}).

### Другие изменения поведения {#v17-behavior-changes}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3864 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3661 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4061 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3826 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3812 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4029 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4002 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3964 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3925 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4011 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3973 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3815 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3802 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3873 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3897 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3793 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3957 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3928 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3831 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4090 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4091 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4097 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4163 -->

- **Переменные среды прокси**: Вызовы внешних сервисов, например получение JWKS, запросы внешней авторизации и получение учётных данных AWS и Azure, теперь используют переменные среды `HTTPS_PROXY`, `HTTP_PROXY`, `ALL_PROXY` и `NO_PROXY`, если `config.callouts.tunnel` не задан. В версии 1.6 эти переменные использовались только при получении учётных данных Google Cloud Platform (GCP). Если среда, в которой работает agentgateway, экспортирует эти переменные для других инструментов, после обновления вызовы внешних сервисов пойдут через этот прокси. Чтобы сохранить прямые вызовы, задайте `NO_PROXY` значение `*`. Подробнее см. [Прокси для вызовов внешних сервисов]({{< link-hextra path="/documentation/configuration/callout-proxy/" >}}).
- **Нормализованный уровень обслуживания**: `llm.serviceTier` теперь принимает одно из значений `standard`, `flex`, `priority` или `reserved` независимо от названия у провайдера. Если agentgateway не распознаёт уровень провайдера, значение остаётся незаданным. Обновите выражения CEL и панели мониторинга, которые сравнивают его со значениями конкретного провайдера, такими как `default`. Подробнее см. [Уровни обслуживания]({{< link-hextra path="/documentation/llm/cost-controls/costs/#service-tiers" >}}).
- **Миграция базы журнала запросов**: При запуске agentgateway добавляет столбцы аналитики в базу журнала запросов, SQLite или PostgreSQL, и заполняет их из существующих строк. На больших базах миграция может занять некоторое время. После миграции более ранняя версия, например 1.6, не запускается с мигрированной базой PostgreSQL, пока вы не удалите новые записи о миграции. Подробнее см. [Миграции схемы]({{< link-hextra path="/documentation/observability/access-logs/database/#schema-migrations" >}}).
- **Веб-интерфейс принимает ID-токены Bearer**: Политика OIDC в `ui.policies.oidc` теперь по умолчанию использует `credentials: sessionOrBearer`. Помимо браузерной сессии, веб-интерфейс принимает ID-токен Bearer в заголовке `Authorization`. Чтобы принимать только браузерные сессии, как в версии 1.6, задайте в политике `credentials: session`. Подробнее см. [Защита веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/secure-ui/" >}}).
- **Имя операции GenAI**: Атрибут `gen_ai.operation.name` в журналах доступа и трассировках теперь отражает тип запроса, например `generate_content`, `embeddings`, `rerank`, `realtime`, `decisions` или `count_tokens`. Для запросов на маршруте типа `detect` записывается операция, соответствующая пути запроса, например `ocr` или `image_generation`, либо `unknown`, если agentgateway не распознаёт путь. В версии 1.6 для всех запросов, кроме Embeddings, записывалось `chat`. Обновите запросы и панели мониторинга, фильтрующие по `chat`. Подробнее см. [Имена операций]({{< link-hextra path="/documentation/observability/traces/attribute-reference/#operation-names" >}}).
- **`tool_choice` и уровень обслуживания в Bedrock**: Клиентские настройки `tool_choice` и значения OpenAI `service_tier` теперь передаются в Bedrock Converse, а не отбрасываются без уведомления. Запросы, принуждающие модель к использованию инструментов, когда она это не поддерживает, например при расширенном размышлении, или запрашивающие неподдерживаемый моделью уровень обслуживания, теперь возвращают ошибку Bedrock. Подробнее см. [Уровень обслуживания]({{< link-hextra path="/integrations/llm/providers/bedrock/#service-tier" >}}).
- **Ограничения частоты по токенам для API, не связанных с чатом**: Ограничения частоты LLM на основе токенов теперь учитывают использование в запросах Embeddings, Rerank, Decisions и SystemOne.
- **Размер буфера LLM**: Стандартный буфер запроса LLM размером 32 МиБ теперь применяется до выполнения политик запросов, а не после.
- **Ответы защитных проверок через вебхуки**: Ответ вебхука `pass`, содержащий любое поле, кроме `reason`, теперь считается ошибкой. То же относится к ответу `mask`, сообщения которого содержат дополнительные поля: раньше такой ответ пропускал содержимое без маскирования. Ошибка обрабатывается согласно `failureMode` проверки. Подробнее см. [Пропуск содержимого вебхуком]({{< link-hextra path="/documentation/llm/prompt-guards/webhooks/#pass" >}}).
- **Ошибки Google Model Armor**: Неуспешный ответ Model Armor теперь считается сбоем проверки и обрабатывается согласно её `failureMode`.
- **Зеркалирование на бэкенде**: Зеркалирование запросов, прикреплённое к бэкенду, теперь выполняется после политик бэкенда, поэтому запросы, отклонённые авторизацией бэкенда, больше не зеркалируются. Зеркалирование, прикреплённое к маршруту, по-прежнему выполняется до политик бэкенда.
- **Пути MCP OpenAPI**: Некорневой путь в URL `host` или поле `path` цели OpenAPI MCP теперь переопределяет префикс пути сервера из схемы. Ранее этот путь игнорировался. Если путь не указан, пустой или корневой, путь сервера из схемы сохраняется. Подробнее см. [Переопределение пути сервера из схемы]({{< link-hextra path="/integrations/mcp/servers/openapi/#override-schema-server-path" >}}).
- **Ответы MCP OpenAPI**: Ответы цели OpenAPI MCP в формате, отличном от JSON, возвращаются как типизированное содержимое MCP, например текст, аудио или двоичный ресурс, вместо оболочки `{code, message}`. Код состояния HTTP ответа `4xx` больше не входит в результат инструмента. Подробнее см. [Содержимое ответа инструмента]({{< link-hextra path="/integrations/mcp/servers/openapi/#tool-response-content" >}}).
- **Ошибки сессий MCP**: Запросы MCP с сохранением состояния и идентификатором сессии, который прокси не может декодировать, например после смены ключа сессий, теперь возвращают `404` вместо `400`. После этого клиенты начинают новую сессию.
- **Состояние gRPC**: Для ошибок, которые сам agentgateway возвращает клиентам gRPC, теперь записывается `grpc-status`. Только серверные ошибки gRPC, такие как `UNAVAILABLE` или `INTERNAL`, помечают бэкенд как неработоспособный. Клиентский статус gRPC от провайдера LLM больше не исключает цель из группы переключения при отказе. Это изменение соответствует обработке ответов HTTP `5xx` и `4xx` в agentgateway.
- **Вызовы политик gRPC**: Если вызов политики gRPC, например к серверу внешней обработки, завершается сбоем до достижения сервиса, agentgateway теперь сообщает соответствующий статус gRPC вместо `UNKNOWN`. Например, ошибки DNS, отказ в соединении и тайм-ауты приводят к `UNAVAILABLE`.
- **Заголовок версии Anthropic**: Agentgateway пересылает клиентский заголовок `anthropic-version`, а не заменяет его. Если клиент не отправляет этот заголовок, agentgateway по-прежнему задаёт значение по умолчанию `2023-06-01`.
- **Запросы Decisions и SystemOne к пользовательским провайдерам**: Провайдер `custom`, в том числе без `formats`, теперь отклоняет запросы `/v1/decisions` и `/v1/systemone` с кодом `400`, если не объявляет формат `decisions` или `systemOne`. В версии 1.6 agentgateway пересылал их без преобразования. Подробнее см. [Пользовательские провайдеры без формата Decisions]({{< link-hextra path="/documentation/llm/api-types/decisions/#custom-provider-requirements" >}}).
- **Проверки `Origin` в CSRF**: Для запроса без заголовка `Sec-Fetch-Site` политика CSRF теперь отклоняет `Origin: null`, если `additionalOrigins` не включает `null`. В версии 1.6 agentgateway считал `Origin: null` отсутствующим источником и разрешал запрос. Проверка совпадения источника теперь сравнивает только хост и игнорирует схему, поэтому прокси, завершающий TLS перед agentgateway, больше не вызывает ложных отклонений. Подробнее см. [CSRF]({{< link-hextra path="/documentation/configuration/security/csrf/" >}}).
- **Переменные среды в гибридном режиме**: В режиме хранения `hybrid` выражение `${VAR}` в ресурсах, сохраняемых через веб-интерфейс или API, теперь остаётся буквальным, кроме поля `params.apiKey` провайдера или модели LLM. В версии 1.6 agentgateway выполнял подстановку. Вводите буквальные значения либо задавайте эти поля в файле конфигурации. Подробнее см. [Режим `hybrid`]({{< link-hextra path="/documentation/setup/storage/#binary-hybrid" >}}).
- **Проверка фильтров**: Неверные настройки фильтров теперь вызывают ошибку проверки конфигурации, а не каждого запроса. Например, больше не загружается конфигурация, в которой `percentage` зеркалирования запросов выходит за диапазон от `0.0` до `1.0`, например `percentage: 50`, или прямой ответ содержит одновременно `body` и `bodyExpression`. Неверные имена или значения заголовков и неверные пути перенаправления или перезаписи также отклоняются. Подробнее см. [Зеркалирование]({{< link-hextra path="/documentation/configuration/resiliency/mirroring/" >}}).
- **Потоки Chat Completions всегда включают сведения об использовании**: Потоковые ответы Chat Completions теперь всегда заканчиваются фрагментом со сведениями об использовании перед `data: [DONE]`, и отключить этот фрагмент нельзя. В версии 1.6 установка `stream_options.include_usage` в `false` отключала его. Убедитесь, что клиентский код обрабатывает этот фрагмент. Он содержит пустой массив `choices`, поэтому код, читающий `choices[0]` из каждого фрагмента, выдаёт ошибку при его получении. Подробнее см. [Сведения об использовании в потоковых ответах]({{< link-hextra path="/documentation/llm/api-types/completions/#usage-in-streamed-replies" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4156 -->

## 🌟 Новые возможности {#v17-new-features}

### API и провайдеры LLM {#v17-llm}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3832 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3839 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3852 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3928 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4018 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3771 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3769 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3823 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4030 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3828 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3776 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4010 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3912 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4152 -->

- **OpenAI Decisions и TypeSafe SystemOne**: Agentgateway напрямую поддерживает API OpenAI Decisions и TypeSafe SystemOne и преобразует запросы между ними. Задайте `provider: typesafe` для подключения к TypeSafe. Подробнее см. [Decisions]({{< link-hextra path="/documentation/llm/api-types/decisions/" >}}) и [TypeSafe]({{< link-hextra path="/integrations/llm/providers/typesafe/" >}}).
- **Провайдер Perplexity**: Задайте `provider: perplexity` в записи `llm.models`, чтобы подключиться к Perplexity со встроенными настройками по умолчанию. Провайдер принимает запросы Responses и Messages, но не Chat Completions. Подробнее см. [Perplexity]({{< link-hextra path="/integrations/llm/providers/perplexity/" >}}).
- **Внешний маршрутизатор для виртуальных моделей**: Виртуальная модель может выбирать целевую модель вызовом внешнего HTTP-сервиса. Задайте `routing.callout` в записи `llm.virtualModels`; при необходимости укажите резервную модель и кэш ответов. Подробнее см. [Маршрутизация через внешний сервис]({{< link-hextra path="/documentation/llm/virtual-models/#callout-routing" >}}).
- **Преобразования HTTP для отдельных моделей**: Задайте `requestTransformation` в записи `llm.models` или в `llm.providers[].defaults` для всех моделей провайдера, чтобы изменять заголовки, тело и метаданные запросов. Значение модели заменяет значение по умолчанию для провайдера. Подробнее см. [Преобразование запросов LLM]({{< link-hextra path="/documentation/llm/transformations/#llm-request-transformation" >}}).
- **Улучшенное преобразование форматов**: Рассуждения от vLLM, OpenRouter и Bedrock сохраняются при большем числе преобразований. Запросы Chat Completions к Anthropic отправляют встроенные части `file` как документы, а не отбрасывают их; часть файла без встроенных данных, например `file_id`, приводит к `400`. Подробнее см. [Зашифрованные рассуждения]({{< link-hextra path="/integrations/llm/providers/bedrock/#encrypted-reasoning" >}}).
- **Больше возможностей CEL в политиках запросов**: Выражения CEL фазы запроса для трафика LLM могут читать `llm.requestModel` до переопределений провайдера и `llmRequest` с разобранным JSON-телом запроса. Подробнее см. [Переменные и функции]({{< link-hextra path="/reference/cel/variables/" >}}).
- **Конечные точки аудио**: Agentgateway распознаёт запросы `/v1/audio/transcriptions`, `/v1/audio/translations` и `/v1/audio/speech`, поэтому политики, журналы и метрики применяются и к аудиотрафику. Для запросов транскрипции и перевода записывается `audio_seconds`, а стоимость может рассчитываться за минуту аудио по новому тарифу каталога `perAudioMinute`. В CEL доступны `llm.audioSeconds`, `llm.costRates.perAudioMinute` и `llm.cost.audioDuration`. Встроенный каталог включает поминутные тарифы для некоторых моделей транскрипции OpenAI, таких как `whisper-1`. Использование запросов синтеза речи не измеряется. Подробнее см. [Аудио]({{< link-hextra path="/documentation/llm/api-types/audio/" >}}).

### Каталог моделей и стоимость {#v17-catalog}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3960 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4016 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3965 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3981 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3661 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3825 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3977 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3970 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4088 -->

Каталог моделей теперь содержит их описание наряду с тарифами. Записи каталога могут включать отображаемое имя, дату выпуска, статус жизненного цикла, ограничения токенов, модальности, возможности и настройки рассуждений.

- **Метаданные моделей в `/v1/models`**: `/v1/models` возвращает метаданные каталога, чтобы клиенты могли узнать возможности каждой модели. Клиенты могут ограничить список параметром запроса `limit` или получить одну модель по адресу `/v1/models/<model-id>`. Ниже приведён фрагмент записи.

  ```json
  {
    "id": "gpt-5.5",
    "object": "model",
    "owned_by": "openai",
    "name": "GPT-5.5",
    "context_window": 1050000,
    "max_input_tokens": 922000,
    "max_tokens": 128000,
    "architecture": {"input_modalities": ["text", "image", "file"], "output_modalities": ["text"]},
    "capabilities": {"reasoning": true, "structured_outputs": true, "tools": true, "temperature": false},
    "supported_parameters": ["max_tokens", "reasoning", "reasoning_effort", "response_format", "structured_outputs", "tool_choice", "tools"]
  }
  ```

  Подробнее см. [Модели]({{< link-hextra path="/documentation/llm/api-types/models/" >}}).
- **Метаданные моделей в CEL**: Запись каталога модели, обслужившей запрос, доступна в CEL как `llm.model`, например `llm.model.limits.context`. Agentgateway задаёт `llm.model` при расчёте стоимости ответа. Если записи модели в каталоге нет, значение остаётся незаданным. Подробнее см. [Использование данных о стоимости]({{< link-hextra path="/documentation/llm/cost-controls/costs/#use-cost-data" >}}).
- **Стоимость по уровню обслуживания**: При расчёте стоимости теперь учитывается уровень обслуживания каждого запроса. Agentgateway записывает его как `llm.serviceTier` для OpenAI, Azure, Anthropic, Bedrock, Vertex AI и Gemini. Уровень тарификации в каталоге может задавать `serviceTier` вместе с `contextOver`, чтобы запросы flex или priority оценивались по фактическим тарифам. Встроенный каталог включает тарифы по уровням обслуживания для моделей, в частности OpenAI, Azure и Vertex AI, а `agctl catalog import` добавляет тарифы уровней Vertex AI Gemini из своего стандартного источника `vertex-pricing`. Вы можете настроить тарифы для других моделей.

  ```yaml
  tiers:
  - serviceTier: priority
    rates: {input: "2.5", output: "15"}
  - serviceTier: priority
    contextOver: 272000
    rates: {input: "5", output: "22.5"}
  ```

  Подробнее см. [Стоимость моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/#advanced-catalog-format" >}}).
- **Тарифы кэша на 1 час и 12 часов**: Записи в кэш с увеличенным временем жизни (TTL), например на 1 час у Anthropic и на 12 часов у OpenAI, тарифицируются по новым ставкам `cacheWriteDetails`, ключами которых служат значения TTL, например `1h` и `12h`. Если для TTL нет ставки, применяется ставка `cacheWrite`. В CEL стоимость для TTL читается с помощью квадратных скобок, например `llm.cost.cacheWriteDetails['1h']`. Подробнее см. [Дополнительно: формат каталога]({{< link-hextra path="/documentation/llm/cost-controls/costs/#advanced-catalog-format" >}}).
- **Бюджеты без окна**: Бюджет ключа API без `window` накапливает использование за весь срок действия, задавая фиксированный лимит расходов. Подробнее см. [Бюджеты отдельных ключей]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/per-key/" >}}).

### Защитные проверки {#v17-guardrails}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3732 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3711 -->

- **Рассуждения и область проверки ответов**: Защитные проверки сканируют открытый текст рассуждений и размышлений в рамках области `messages`. Защитные проверки промптов ответов поддерживают `scope`. Подробнее см. [Область проверки]({{< link-hextra path="/documentation/llm/prompt-guards/overview/#scope" >}}).
- **Обработчик CEL для защитных проверок MCP**: Используйте `kind: expression` в `mcpGuardrails.processors`, чтобы отклонять или преобразовывать запросы и ответы MCP с помощью CEL. Внешний сервер политик не требуется.

  ```yaml
  mcpGuardrails:
    processors:
    - kind: expression
      methods: {"tools/call": request}
      condition: mcp.params.name == 'restricted_tool'
      reject: "This tool is unavailable"
  ```

  Подробнее см. [Настройка защитных проверок CEL]({{< link-hextra path="/documentation/mcp/guardrails/cel/" >}}).

### Безопасность и идентификация {#v17-security}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3826 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3903 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3821 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3936 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3864 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4158 -->

- **OIDC с токенами Bearer**: Задайте `credentials: sessionOrBearer` в политике OIDC, чтобы принимать ID-токен Bearer наряду с браузерной сессией. Тогда одна политика охватывает браузерные клиенты и клиенты API. С `credentials: permissive` браузеры по-прежнему проходят вход, а остальные запросы передаются другим политикам аутентификации. Используйте `permissive` вместе с политикой `authorization`, поскольку сам по себе этот режим не отклоняет неаутентифицированные запросы. Подробнее см. [Токены Bearer для клиентов API]({{< link-hextra path="/documentation/configuration/security/oidc/#bearer-id-tokens" >}}).
- **Учётные данные бэкенда из CEL**: Ключ аутентификации бэкенда можно вычислять выражением CEL, например из значения, возвращённого сервером внешней авторизации. Задайте `backendAuth.key.expression` или `expression` в записи `backendAuth.credentials`. Подробнее см. [Вычисление ключа из запроса]({{< link-hextra path="/documentation/configuration/security/backend-authn/key/#key-expression" >}}).
- **Аутентификация MCP с передачей токена**: Аутентификация MCP теперь работает с политикой JWT, задающей `preserveToken: true`. Подробнее см. [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/mcp-authn/" >}}).
- **Вызовы внешних сервисов через прокси**: Направляйте запросы, которые agentgateway выполняет от своего имени, например получение JWKS, обнаружение OIDC, внешнюю авторизацию и получение учётных данных облачных провайдеров, через HTTP-прокси. Задайте `config.callouts.tunnel` или используйте стандартные переменные среды прокси. Подробнее см. [Прокси для вызовов внешних сервисов]({{< link-hextra path="/documentation/configuration/callout-proxy/" >}}).
- **Авторизация MCP без ID**: Agentgateway теперь отклоняет запросы MCP, кроме `notifications/*`, с кодом `400`, если у них нет пригодного JSON-RPC `id`. В версии 1.6 запрос `tools/call` без `id` достигал сервера MCP без авторизации MCP. Подробнее см. [Авторизация MCP]({{< link-hextra path="/documentation/configuration/security/mcp-authz/" >}}).

### Наблюдаемость {#v17-observability}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3850 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4061 -->

- **Сессии агентов**: Agentgateway определяет сессию агента, к которой относится запрос, по известным заголовкам агентов, например `x-claude-code-session-id`. Выражения CEL могут читать идентификатор сессии как `request.agent.session`, а база журнала запросов записывает его как `agentgateway.session`. Чтобы определять сессии самостоятельно, задайте для `config.standardAttributes.session` выражение CEL. Подробнее см. [Сессии агентов]({{< link-hextra path="/reference/cel/variables/#agent-sessions" >}}).
- **Расширенная аналитика**: База журнала запросов записывает токены чтения и записи кэша, токены рассуждений, время до первого токена и время на выходной токен. `agctl standalone analytics` сводит данные о запросах, ошибках, токенах, стоимости, времени до первого токена, токенах в секунду и доле попаданий в кэш. Результаты можно группировать по провайдеру, модели, статусу, пользователю или любому записанному атрибуту, а также распределять по временным интервалам или гистограммам задержек.

  ```sh
  agctl standalone analytics --by provider,model --since 168h
  agctl standalone analytics --by agentgateway.user --provider openai
  agctl standalone analytics --by model,ttft
  ```

  Подробнее см. [Запрос аналитики с помощью agctl]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/#cli" >}}).

### MCP {#v17-mcp}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3976 -->

- **Очистка сессий между репликами**: Запросы `DELETE` протокола Streamable HTTP с сохранением состояния теперь возобновляют сессию до того, как agentgateway закрывает сессии вышестоящих серверов. Любая реплика с тем же ключом сессий может закрыть эти сессии.

### Управление трафиком и эксплуатация {#v17-operations}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3797 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3833 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4012 -->

- **Сбор нативных гистограмм**: PodMonitor автономного Helm-чарта поддерживает сбор нативных гистограмм, переназначение меток и переназначение меток метрик. Сбор нативных гистограмм отключён по умолчанию и требует Prometheus v3.8.0 или новее и Prometheus Operator v0.88.0 или новее. Подробнее см. [Сбор нативных гистограмм]({{< link-hextra path="/documentation/observability/metrics/prometheus/#native-histograms" >}}).
- **Плавное завершение соединений HTTP/1**: Когда agentgateway завершает активные соединения или соединение достигает максимальной длительности, клиенты HTTP/1 получают `Connection: close` в следующем ответе, чтобы корректно закрыть соединение. Подробнее см. [Остановка и завершение соединений]({{< link-hextra path="/documentation/configuration/static-configuration/#shutdown-drain" >}}).
- **Назначения по имени хоста от сервиса выбора конечной точки**: Задайте `destinationMode: passthrough` в `inferenceRouting`, чтобы сервис выбора конечной точки (EPP) мог выбрать DNS-имя хоста, например балансировщик нагрузки в другом кластере. Подробнее см. [Назначения по имени хоста]({{< link-hextra path="/documentation/llm/inference/#hostname-destinations" >}}).

### Интерфейс командной строки и веб-интерфейс {#v17-cli-ui}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/4032 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3994 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4008 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4004 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4013 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3803 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4020 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3923 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3919 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3038 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3179 -->

- **`agctl standalone`**: Управляйте автономным agentgateway через его административный API. Используйте `get`, `apply` и `delete` для ресурсов, таких как модели, политики и цели MCP. Используйте `keys` и `budgets` для управления ключами API и проверки их бюджетов. Подробнее см. [Управление ресурсами с помощью agctl]({{< link-hextra path="/documentation/operations/config-resources/#agctl" >}}).
- **Резервные варианты и периоды ожидания LiteLLM**: `agentgateway import --from litellm` преобразует `default_fallbacks` LiteLLM в переключение при отказе на основе приоритетов, а `allowed_fails` и `cooldown_time` — в исключение неработоспособных моделей. Подробнее см. [Импорт резервных вариантов]({{< link-hextra path="/documentation/configuration/import/#fallbacks" >}}).
- **Редактирование исходного YAML**: Редакторы форм в веб-интерфейсе имеют режим исходного YAML. Поля, которые форма не поддерживает, сохраняются при сохранении. Подробнее см. [Редактирование ресурса в YAML]({{< link-hextra path="/documentation/setup/ui/launch-ui/#raw-mode" >}}).
- **Другие улучшения веб-интерфейса**: Обязательные поля, справка по схеме и ошибки отображаются рядом с каждым полем. Страница верхнего уровня **Settings** объединяет общие настройки шлюза, Client Setup включает инструкцию для Continue, ключ API можно ротировать с автоматически сгенерированным значением, а фильтры на страницах **Logs** и **Analytics** поддерживают поиск. Подробнее см. [Settings]({{< link-hextra path="/documentation/setup/ui/launch-ui/#tour-settings" >}}).

## 🐛 Исправления {#v17-fixes}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/3746 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3940 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3773 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3721 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3759 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3764 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3853 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3920 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3676 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3899 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3888 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3893 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3774 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3786 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3894 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4062 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4057 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3892 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3863 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4050 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4067 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4096 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4059 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3878 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3966 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4105 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4109 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/3898 -->

**Управление трафиком**

- Внешняя авторизация с `includeRequestBody` без `maxRequestBytes` больше не отклоняет каждый запрос с телом кодом `413`. По умолчанию лимит составляет 8192 байта.
- Вызовы CEL, такие как `contains(a, b)`, `startsWith`, `endsWith` и `matches`, теперь читают второй аргумент. Раньше они игнорировали его, поэтому `contains(x, y)` всегда возвращал `true`.
- Политики повторных попыток могут задавать `attempts: 0`, чтобы отключить повторные попытки; если число попыток не указано, по-прежнему выполняется одна повторная попытка. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4180 -->
<!-- Held for the 1.8 release cut, not in the triage keep list. Restore or delete then:
- External authorization and rate-limit trace logs no longer include response header, query-parameter, or body values that might contain credentials. (ref: https://github.com/agentgateway/agentgateway/pull/4139)
- Substrate TLS passthrough egress that does not match an allowed destination is blocked at ClientHello instead of completing TLS and returning HTTP `403`. (ref: https://github.com/agentgateway/agentgateway/pull/4093)
-->

**LLM**

- Использование и стоимость теперь включают токены рассуждений OpenAI-совместимых ответов, например Gemini, входные токены и токены кэша потоковых ответов Anthropic на маршрутах `detect`, а также каждую итерацию ответов Anthropic, сообщающих `usage.iterations`, например при уплотнении на стороне сервера. Ранее эти токены не учитывались.
- Преобразование Bedrock сохраняет маркеры кэша промптов при удалении неподдерживаемого содержимого, передаёт TTL кэша Anthropic точкам кэширования Bedrock и больше не делает кэш промптов недействительным из-за системных сообщений посреди потока.
- Встроенные OpenAI-совместимые провайдеры, такие как Groq и DeepInfra, больше не дублируют базовый путь, например `/v1/v1/...`, на маршрутах Detect и Passthrough.
- Схемы инструментов Gemini, использующие `oneOf`, больше не возвращают пустые вызовы инструментов. Запросы Messages и Responses сохраняют подпись рассуждений Gemini 3, поэтому циклы вызова инструментов больше не завершаются ошибкой `400`.
- Passthrough больше не завершается сбоем на потоках SSE с незавершённым последним событием.
- Модели Claude в Azure AI Foundry теперь следуют соглашению Anthropic о токенах кэша промптов при нормализации количества токенов и стоимости.
- Бюджет ключа API на уровне маршрута больше не заменяет бюджет на уровне шлюза.
- Встроенный каталог моделей сохраняет устаревшие модели, которые провайдеры ещё обслуживают, чтобы стоимость запросов к ним продолжала рассчитываться. `agctl catalog import` теперь включает устаревшие модели по умолчанию. Чтобы исключить их, задайте `--legacy=false`.

**MCP**

- Правила авторизации бэкенда для запросов MCP оценивают преобразованные имена инструментов после выполнения преобразований тела на уровне маршрута.
- Повторяющиеся имена целей MCP теперь вызывают ошибку проверки конфигурации. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4160 -->
- Аутентификация MCP формирует URL JWKS без двойной косой черты, если значение issuer оканчивается на `/`.
- Запросы `POST` MCP Streamable HTTP могут перечислять `application/json` и `text/event-stream` в отдельных строках заголовка `Accept`, а не в одном значении через запятую.
- Ответы MCP теперь учитывают тайм-аут отсутствия данных в ответе `responseIdleTimeout`, который раньше не применялся на маршрутах MCP. Ответ, в том числе поток SSE, теперь завершается, если не передаёт данные дольше этого тайм-аута.
- Условия целей MCP теперь проверяются для каждого запроса сессии, а не только при её инициализации. Запрос, условия которого выбирают другие цели, чем у сессии, возвращает `404`, и клиент начинает новую сессию. Подробнее см. [Условия целей]({{< link-hextra path="/integrations/mcp/servers/virtual/#target-conditions" >}}).
- Перезагрузка конфигурации, совпавшая по времени с созданием сессии MCP, больше не приводит к зависанию agentgateway.
- Повторно используемые сессии MCP с сохранением состояния теперь применяют защитные проверки MCP текущего маршрута, как уже происходило с авторизацией MCP. Запрос с зашифрованным идентификатором сессии, выданным другим бэкендом MCP, возвращает `404`, и клиент начинает новую сессию. Раньше сессия могла пропустить защитные проверки другого маршрута или попасть на другой бэкенд.

**Веб-интерфейс**

- Песочницы MCP и LLM больше не отправляют неявно учётные данные сессии пользователя, выполнившего вход.

**Эксплуатация**

- При перезагрузке конфигурации в автономном режиме теперь отслеживаются файлы, которые agentgateway читает при разборе, например файлы сертификатов `backendTLS.root`, файлы `params.apiKey`, файлы htpasswd, учётные данные GCP и учётные данные клиента OAuth, поэтому последующие изменения файлов подхватываются без перезапуска процесса.
- `/config_dump` теперь скрывает URL баз данных, в которых ранее отображался пароль.
- Конечная точка метрик теперь по умолчанию задаёт заголовок `Content-Type` равным `application/openmetrics-text`. Ранее сборщики, не запрашивавшие OpenMetrics, получали `Content-Type: text/plain` и могли разбирать ответ как классический текстовый формат Prometheus. Например, Datadog Agent без `use_latest_spec: true` отбрасывал все метрики-счётчики без ошибки. Браузеры по-прежнему получают `text/plain`, чтобы отображать метрики. Подробнее см. [Формат метрик]({{< link-hextra path="/documentation/observability/metrics/overview/#metrics-format" >}}).
