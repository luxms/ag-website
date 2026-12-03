---
title: Примечания к выпуску
weight: 20
description: Новые возможности, изменения и исправления в каждом выпуске agentgateway в автономном режиме.
---

Ознакомьтесь с примечаниями к выпускам agentgateway в автономном режиме.

> [!NOTE]
> Подробнее см. [примечания к выпускам в репозитории agentgateway на GitHub](https://github.com/agentgateway/agentgateway/releases).

## ✨ Главное {#v18-highlights}

Ознакомьтесь с основными нововведениями выпуска agentgateway 1.8, затем перейдите к разделу [несовместимых изменений](#v18-breaking-changes).

- **[Нативные конечные точки Bedrock](#v18-bedrock-runtime-uses-native-endpoints-by-default)**: Чат-запросы к Bedrock Runtime по умолчанию используют нативный API каждой модели, что позволяет избежать преобразования формата для таких клиентов, как Claude Code и Codex.
- **[Предпочтительные конечные точки при обнаружении моделей](#v18-llm)**: `/v1/models` перечисляет предпочтительный API каждой модели, чтобы клиенты могли выбрать API, не требующий преобразования.
- **[Decisions и SystemOne повсюду](#v18-decisions)**: Decisions и SystemOne работают с Gemini, Azure OpenAI и Copilot. CoreWeave и Nebius добавлены как встроенные провайдеры.
- **[Конечные точки MCP и Skills](#v18-mcp)**: Упрощённая конфигурация `mcp` может обслуживать несколько конечных точек MCP, а расширение MCP Skills позволяет агентам обнаруживать и загружать навыки через шлюз.
- **[Эксплуатация](#v18-observability)**: Журналы доступа могут записывать каждый исходящий вызов, новая политика сжимает ответы, пути запросов можно нормализовать, а веб-интерфейс — размещать под любым префиксом пути.

## 🔥 Несовместимые изменения {#v18-breaking-changes}

Перед обновлением изучите несовместимые изменения. В частности, Bedrock теперь по умолчанию использует нативные конечные точки, для которых может потребоваться дополнительное разрешение IAM; при определении пользователя по умолчанию приоритет отдаётся email из JWT, а параметр `passthrough` модели снова принудительно включает сквозную передачу для любого пути.

### Bedrock по умолчанию использует нативные конечные точки {#v18-bedrock-runtime-uses-native-endpoints-by-default}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/4300 -->

Чат-запросы к Bedrock Runtime теперь направляются на нативные конечные точки Anthropic Messages, OpenAI Chat Completions и Responses в Bedrock Runtime вместо преобразования в Converse. Например, модели Claude получают запросы Anthropic Messages по пути `/anthropic/v1/messages`. Это позволяет избежать преобразования формата для таких клиентов, как Claude Code и Codex. Agentgateway по-прежнему использует Converse там, где возможностей нативных API недостаточно, например для запросов Responses к моделям Claude, или для моделей без нативного API, таких как Amazon Nova.

Для авторизации нативных конечных точек используются те же действия `bedrock:InvokeModel` и `bedrock:InvokeModelWithResponseStream`, что и для Converse. Однако запросам, которые теперь направляются на нативную конечную точку OpenAI Responses, например запросам Messages и Responses к моделям `openai.*`, также требуется `bedrock:InvokeModel` для проекта Bedrock по умолчанию в вашей учётной записи. Поэтому роль, разрешающая эти действия только для ресурсов моделей, может получить отказ. Нативный Runtime также не принимает некоторые возможности, которые поддерживал Converse: инструменты `web_search` в запросах Messages и бета-возможности `oauth-*` удаляются. Возможности, доступные только в Converse, например метаданные отдельных запросов для атрибуции, не применяются к запросам через нативную конечную точку.

**Что нужно сделать**:

* Перед обновлением убедитесь, что роль AWS шлюза разрешает `bedrock:InvokeModel` не только для моделей, но и для проекта по умолчанию. Подробнее см. [Responses API](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-responses-api.html) в документации AWS.
* Чтобы сохранить поведение версии 1.7, при котором каждый чат-запрос Runtime преобразуется в Converse, задайте переменной окружения `AGENTGATEWAY_BEDROCK_RUNTIME_CONVERSE` значение `true` в окружении процесса agentgateway и перезапустите agentgateway. Только точное значение `true` отключает новое поведение. Другие значения, например `1` и `TRUE`, сохраняют использование нативных конечных точек.

Подробнее см. [Bedrock Mantle]({{< link-hextra path="/integrations/llm/providers/bedrock/#bedrock-mantle" >}}).

### При определении пользователя по умолчанию приоритет отдаётся email из JWT {#v18-default-user-jwt-email}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/4430 -->

Если `config.standardAttributes.user` не задан, `agentgateway.user` теперь определяется сначала по `jwt.email`, затем по `jwt.sub`, а затем по метаданным API-ключа (`agentgateway.dev/owner`, `user`, `owner`). Поле `name` API-ключа больше не используется, поскольку оно обозначает ключ, а не пользователя.

Это означает следующее:

* Пользователи JWT записываются по email вместо `sub`, поэтому история журналов запросов и аналитики одного человека разделяется на периоды до и после обновления.
* Для новых API-ключей, создаваемых в веб-интерфейсе, владельцем становится email создателя. Существующие ключи сохраняют владельца на основе `sub`.
* Запросы, содержащие и JWT, и API-ключ, относятся к пользователю JWT, а не к владельцу ключа.

**Что нужно сделать**: Чтобы сохранить поведение версии 1.7, задайте для `config.standardAttributes.user` прежнее выражение:

```yaml
config:
  standardAttributes:
    user: 'coalesce(apiKey["agentgateway.dev/owner"], apiKey.user, apiKey.name, apiKey.owner, jwt.sub, jwt.email, basicAuth.username, source.identity.namespace + "/" + source.identity.serviceAccount, source.subjectCn, null)'
```

### `passthrough` модели принудительно включает сквозную передачу {#v18-passthrough-path-model-transformations}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/4185 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4188 -->

Параметр `passthrough` модели снова означает «всегда передавать без обработки», как указано в документации. В версии 1.7 он применялся только к путям, которые agentgateway не распознавал, поэтому известные API, например `/v1/chat/completions`, по-прежнему разбирались. Теперь модели с заданным `passthrough` передают каждый запрос без разбора.

Преобразования моделей также переписывают идентификатор модели в пути запросов Bedrock, Vertex AI и Gemini, а не только поле `model` в теле запроса.

**Что нужно сделать**: Чтобы известные API обрабатывались, удалите параметр `passthrough` из модели. Подробнее см. [сквозная передача и определение конечных точек]({{< link-hextra path="/documentation/configuration/traffic-management/llm/#llm-passthrough-precedence" >}}).

### Повторяются запросы с более крупными телами {#v18-retry-body-buffer}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/4140 -->

Ранее повторные попытки применялись только к запросам с телом до 64 Кб. Теперь тела размером до ограничения буфера запросов (`frontendPolicies.http.maxBufferSize`, по умолчанию 2 Мб или 32 Мб для запросов LLM) буферизуются и отправляются повторно, что увеличивает потребление памяти на маршрутах с повторными попытками.

**Что нужно сделать**: Чтобы ограничить потребление памяти, уменьшите `maxBufferSize`. Подробнее см. [повторные попытки запросов с большими телами]({{< link-hextra path="/documentation/configuration/resiliency/retries/#large-bodies" >}}).

### Строгая проверка полей аутентификации бэкенда {#v18-strict-validation-for-backend-authentication-fields}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/4514 -->

Конфигурации автономного режима с неизвестными полями или опечатками в полях `backendAuth` теперь приводят к ошибке запуска вместо загрузки с игнорированием этих полей. Сокращённая форма `backendAuth.key`, например `key: main-key`, также может содержать записи `credentials` на том же уровне. Подробнее см. [статические ключи и сквозная передача]({{< link-hextra path="/documentation/configuration/security/backend-authn/key/" >}}).

### Другие изменения поведения {#v18-behavior-changes}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/4250 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4316 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4341 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4226 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4305 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4405 -->

- **Причины ответов**: Ответы, сформированные политиками, записываются в журнал с конкретной причиной, например `ExtAuth`, `ExtProc`, `Authorization`, `InvalidRequest` или `ModelRouting`, вместо `DirectResponse`. Обновите панели мониторинга и оповещения, которые фильтруют по `DirectResponse`. Отказы внешней авторизации бэкенда MCP также возвращают статус и ответ сервиса авторизации вместо `500`.
- **Ошибки ограничения буфера**: При превышении ограничения буфера телом запроса или ответа теперь записывается ошибка и возвращается ответ `413` или `502` с телом `request body too large` или `upstream response too large`.
- **Маршрутизация инференса на этапе ответа**: Немедленный ответ компонента выбора конечной точки на этапе ответа теперь отправляется клиенту, а не игнорируется.
- **Стандартные атрибуты**: Стандартные атрибуты, например `agentgateway.user`, всегда включаются в журналы доступа.
- **Маскирование защитной проверкой через вебхук**: Если защитная проверка через вебхук маскирует сообщения и возвращает то же число сообщений с теми же ролями, изменения применяются на месте. Вызовы инструментов, изображения и маркеры `cache_control` сохраняются.
- **Ошибки gRPC**: Локальные ошибки, например отсутствие сервиса или бэкенда, передаются клиентам gRPC как `UNAVAILABLE` вместо `UNKNOWN`, чтобы клиенты могли повторить запрос.
- **Тайм-аут запросов MCP через stdio**: Запросы к целевому серверу MCP типа `stdio` теперь по умолчанию завершаются по тайм-ауту через 10 секунд, а клиент получает ответ `504`. В версии 1.7 запросы `stdio` не имели предельного времени выполнения. Чтобы дать длительным вызовам инструментов больше времени, задайте `mcp.policies.timeout.backendRequestTimeout`. В конфигурации на основе маршрутов вместо этого задайте `routes[].policies.timeout.backendRequestTimeout`. Подробнее см. [stdio]({{< link-hextra path="/integrations/mcp/servers/stdio/" >}}).
- **Стоимость bcrypt выше `14` игнорируется**: При загрузке учётных данных базовая аутентификация игнорирует записи htpasswd со стоимостью bcrypt выше `14`, поэтому запросы с учётными данными этих пользователей теперь получают ответ `401`. Чтобы восстановить доступ, повторно хешируйте соответствующие пароли со стоимостью `14` или ниже.

## 🔒 Безопасность {#v18-security-advisories}

В этом выпуске исправлены следующие уязвимости:

- **Средняя (4.3):** [Обход ограничений loopback и link-local для динамических бэкендов в режиме маршрута CONNECT](https://github.com/agentgateway/agentgateway/security/advisories/GHSA-8qfj-9cv9-8898) <!-- ref: https://github.com/agentgateway/agentgateway/pull/4528 -->
- **Средняя (4.2):** [Сессии MCP с сохранением состояния могут сохранять учётные данные бэкенда между маршрутами](https://github.com/agentgateway/agentgateway/security/advisories/GHSA-gghm-86rw-mm23) <!-- ref: https://github.com/agentgateway/agentgateway/pull/4532 -->
- **Низкая (3.1):** [Неограниченные метки Prometheus](https://github.com/agentgateway/agentgateway/security/advisories/GHSA-jpww-24cc-55hq) <!-- ref: https://github.com/agentgateway/agentgateway/pull/4530 -->
- **Низкая:** [Запросы обновления до h2c могут туннелироваться в обход политик маршрута при некорректных бэкендах](https://github.com/agentgateway/agentgateway/security/advisories/GHSA-865q-jmwq-g7g3) <!-- ref: https://github.com/agentgateway/agentgateway/pull/4533 -->

## 🌟 Новые возможности {#v18-new-features}

### API и провайдеры LLM {#v18-llm}

- **Провайдеры CoreWeave и Nebius**: CoreWeave Serverless Inference и Nebius Token Factory доступны как встроенные провайдеры с ценами в каталоге. Задайте `provider: coreweave` или `provider: nebius`. Подробнее см. [CoreWeave Serverless Inference]({{< link-hextra path="/integrations/llm/providers/coreweave/" >}}) и [Nebius Token Factory]({{< link-hextra path="/integrations/llm/providers/nebius/" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4463 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4225 -->
- **Эмбеддинги Copilot**: `/v1/embeddings` работает с Copilot, в том числе для клиентов, отправляющих `input` одной строкой. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4240 -->
- **Предпочтительные конечные точки**: `/v1/models` перечисляет `preferred_endpoints` для каждой модели, чтобы клиенты могли выбрать API, не требующий преобразования. Записи каталога могут использовать `endpoints` для обозначения моделей, не предназначенных для чата, например моделей эмбеддингов или изображений. Подробнее см. [модели]({{< link-hextra path="/documentation/llm/api-types/models/" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4272 -->

  ```json
  {
    "id": "claude-opus-5-5",
    "owned_by": "aws.bedrock",
    "preferred_endpoints": ["/messages"]
  }
  ```

- **Вложенные виртуальные модели**: Виртуальная модель может ссылаться на другую виртуальную модель как на целевую. Подробнее см. [виртуальные модели]({{< link-hextra path="/documentation/llm/virtual-models/" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4216 -->
- **Метаданные переключения при отказе**: Виртуальные модели с переключением при отказе перечисляют в `/v1/models` контекстное окно, ограничения токенов и модальности своих целевых моделей, как модели со взвешенным и условным выбором. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4313 -->
- **Повторные попытки в `llm.policies`**: `llm.policies` принимает `retry`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4424 -->

  ```yaml
  llm:
    policies:
      retry:
        attempts: 2
        codes: [429]
        backoff: 5s
  ```

- **Улучшения преобразования форматов**:
  - Документы, изображения и файлы преобразуются, а не молча отбрасываются при преобразовании Messages в Responses, Responses в Chat Completions, а также Chat Completions или Messages в Bedrock. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4127 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4529 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4199 -->
  - Ошибки Anthropic в середине потока доходят до клиентов Chat Completions как фрагменты с ошибкой вместо обрыва потока. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4270 -->
  - Поддерживаются нативные запросы Gemini `:streamGenerateContent` без `?alt=sse`; в ответ они получают массив JSON. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4554 -->
  - Схемы структурированного вывода поступают в Gemini и Vertex AI без изменений как `responseJsonSchema`, поэтому стандартные ключевые слова JSON Schema, например `$defs`, `$ref` и `anyOf`, сохраняются. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4261 -->
  - Gemma 4 и Gemini 4 получают `thinkingLevel` вместо `thinkingBudget`, поэтому `reasoning_effort` больше не вызывает ошибок бюджета рассуждений Google. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4151 -->
  - Бета-возможность `advanced-tool-use` в Claude Code сопоставляется с эквивалентами Bedrock, а Vertex AI удаляет неподдерживаемые значения `anthropic-beta`. Чтобы переопределить список, задайте `AGENTGATEWAY_VERTEX_ANTHROPIC_BETA_HEADERS`. Подробнее см. [бета-заголовки Anthropic]({{< link-hextra path="/integrations/llm/providers/vertex/#anthropic-beta-headers" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4420 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4416 -->
  - Подсчёт токенов Anthropic работает с Bedrock и с путём Vertex AI `count-tokens:rawPredict`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4555 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4556 -->

### Decisions и SystemOne повсюду {#v18-decisions}

<!-- ref: https://github.com/agentgateway/agentgateway/pull/4402 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4277 -->
<!-- ref: https://github.com/agentgateway/agentgateway/pull/4222 -->

В версии 1.7 agentgateway нативно поддерживал OpenAI Decisions и TypeSafe SystemOne и преобразовывал запросы между ними. Версия 1.8 добавляет Gemini, Azure OpenAI и GitHub Copilot как бэкенды. Клиенты продолжают использовать свой API, а agentgateway преобразует запрос и ответ, включая ошибки, для бэкенда, обслуживающего модель.

| Бэкенд | Клиент Decisions (`/v1/decisions`) | Клиент SystemOne (`/v1/systemone`) |
| --- | --- | --- |
| OpenAI | Нативно | С преобразованием |
| TypeSafe | С преобразованием | Нативно |
| Gemini (новый) | С преобразованием | С преобразованием |
| Azure OpenAI (новый) | Нативно | Нативно (Foundry) |
| GitHub Copilot (новый) | С преобразованием | Нативно |

Например, клиент OpenAI Decisions может использовать модель решений Gemini без каких-либо изменений.

```yaml
llm:
  models:
  - name: gemini-decision-1
    provider: gemini
```

```sh
curl localhost:4000/v1/decisions -d '{
  "model": "gemini-decision-1",
  "input": "The package was left in the rain and the box is soaked through.",
  "questions": [{"type": "predicate", "name": "visible_damage", "instructions": "Does the customer report visible damage?"}]
}'
```

Подробнее см. [поддерживаемые провайдеры]({{< link-hextra path="/documentation/llm/api-types/decisions/#supported-providers" >}}).

### Каталог моделей и стоимость {#v18-catalog}

- **Уровни fast и ultrafast**: Быстрый режим Anthropic и запросы OpenAI ultrafast записываются как уровни обслуживания `fast` и `ultrafast` и тарифицируются по их ставкам. Подробнее см. [уровни обслуживания]({{< link-hextra path="/documentation/llm/cost-controls/costs/#service-tiers" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4363 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4259 -->
- **Имена моделей с датой**: Имена моделей с суффиксом даты, например `gpt-5.5-2026-10-01`, и короткие имена Claude в Vertex AI сопоставляются с записями каталога для определения стоимости. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4549 -->
- **Исходная модель**: `llm.originalModel` хранит модель, запрошенную клиентом до применения виртуальной модели, псевдонима или переписывания тела. При поиске стоимости сначала используется модель ответа, затем модель запроса, затем исходная модель. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4215 -->

### MCP {#v18-mcp}

- **Конечные точки MCP в упрощённой конфигурации**: Блок `mcp` принимает `endpoints`, поэтому для нескольких путей MCP, каждый со своими серверами и политиками, больше не требуется полная конфигурация `binds`. Конечные точки наследуют настройки и политики верхнего уровня. Политика конечной точки заменяет общую политику того же типа, кроме правил авторизации, которые объединяются. В веб-интерфейсе серверы MCP группируются по конечным точкам, политики MCP можно применять к конкретной конечной точке, а в среде тестирования можно выбрать конечную точку. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4473 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4527 -->

  ```yaml
  mcp:
    targets: [time]               # served at /mcp
    policies:
      mcpAuthorization:
        rules: [{deny: 'mcp.tool.name == "delete_db"'}]
    endpoints:
    - path: /sales/mcp
      targets: [crm]
      policies:
        mcpAuthorization:
          rules: [{allow: 'jwt.team == "sales"'}]   # added to the shared rules
  ```

- **Расширение Skills**: Agentgateway поддерживает расширение MCP Skills, в том числе для мультиплексированных целевых серверов, чтобы агенты могли обнаруживать и загружать навыки через шлюз. Подробнее см. [навыки MCP]({{< link-hextra path="/documentation/mcp/spec-compatibility/#skills" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4214 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4490 -->
- **Предварительно зарегистрированные клиенты с любым IdP**: `clientId` работает с каждым провайдером аутентификации MCP, в том числе при отсутствии провайдера, что позволяет использовать IdP без динамической регистрации клиентов, например Auth0 и PingFederate. Подробнее см. [поддерживаемые провайдеры]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn/#providers" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4477 -->
- **Истёкшие токены субъекта**: Истёкшие токены субъекта OAuth отклоняются с `401` до обмена токенами, в том числе для Cross App Access (ID-JAG), чтобы клиенты обновили токены и повторили запрос. Ранее клиенты получали ошибки HTTP `500` в течение примерно 60 секунд после истечения токена. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4006 -->
- **Метрики результатов запросов**: Метрики MCP имеют метку `outcome` (`success`, `tool_error`, `protocol_error`, `gateway_error` или `unknown`), позволяющую отслеживать ошибки инструментов, возвращаемые с HTTP `200`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4182 -->
- **Защитные проверки задач**: Обработчики запросов `mcpGuardrails` охватывают методы `tasks/*`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4493 -->

### Управление трафиком {#v18-traffic-management}

- **Сжатие**: Новая политика `compression` сжимает ответы с помощью gzip, brotli, deflate или zstd и может распаковывать тела запросов до выполнения политик, анализирующих тело. Подробнее см. [сжатие]({{< link-hextra path="/documentation/configuration/traffic-management/compression/" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4178 -->

  ```yaml
  policies:
    compression:
      response:
        compress:
          algorithms: [zstd, gzip]
      request:
        decompress: {}
  ```

- **Нормализация путей**: `frontendPolicies.http.normalize` нормализует пути запросов до маршрутизации с помощью `mergeSlash`, `dotSegment`, `decodeUnreserved`, `rejectEscapedSlash` и `unescapeSlash`. Подробнее см. [нормализация путей перед сопоставлением]({{< link-hextra path="/documentation/configuration/traffic-management/matching/#normalize-paths" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4253 -->
- **Интервал обновления DNS**: `config.dns.maxTtl` ограничивает время использования разрешённого адреса для бэкендов, чьи адреса меняются быстрее, чем истекает объявленный TTL. Подробнее см. [ограничение времени кэширования DNS]({{< link-hextra path="/documentation/configuration/static-configuration/#dns-max-ttl" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4304 -->

### Наблюдаемость {#v18-observability}

- **Исходящие вызовы в CEL**: Журналы доступа могут читать `upstreamCalls`, где записывается каждый исходящий вызов, включая запросы MCP и вызовы политик, например обмен токенами, с его целью, заголовками запроса, статусом и длительностью. Например, чтобы записывать аудиторию токена, отправленного каждому целевому серверу MCP: <!-- ref: https://github.com/agentgateway/agentgateway/pull/4044 -->

  ```yaml
  frontendPolicies:
    accessLog:
      add:
        mcp_token_aud: 'upstreamCalls.filter(c, c.subtype == "Mcp").map(c, unvalidatedJwtPayload(c.request.headers.authorization.split(" ")[1]).aud)'
  ```

  Подробнее см. [запись исходящих вызовов в журналы доступа]({{< link-hextra path="/reference/cel/yaml-and-examples/#log-outbound-calls-from-access-logs" >}}).
- **Дополнительные атрибуты LLM**: Спаны LLM включают `gen_ai.response.id` и `gen_ai.response.finish_reasons`. В CEL добавлены `llm.responseId`, `llm.finishReasons` и `llm.params.reasoning_effort`; последний нормализует запрошенный клиентом уровень усилий рассуждения для OpenAI, Anthropic и Gemini. Подробнее см. [атрибуты генеративного ИИ]({{< link-hextra path="/documentation/observability/traces/attribute-reference/#generative-ai-attributes-llm" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4483 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4186 -->
- **Метрики активных запросов и соединений**: `agentgateway_requests_active` и `agentgateway_upstream_connections_active` отражают выполняющиеся запросы и соединения с бэкендами для каждого бэкенда. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4187 -->
- **Журналы доступа OTLP**: Записи журналов OTLP включают тело, например `POST /v1/messages 200`, и временную метку. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4312 -->
- **Обнаружение моделей в журналах**: Запросы к `/v1/models` сохраняются в базе журналов запросов с `gen_ai.operation.name: model_discovery`, а веб-интерфейс Logs показывает их как записи **Model discovery**. Подробнее см. [имена операций]({{< link-hextra path="/documentation/observability/traces/attribute-reference/#operation-names" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4500 -->
- **Хранение журналов запросов можно отключить**: Задайте `config.logging.database.enabled: false`, чтобы прекратить сохранение журналов запросов в базе данных, сохранив `config.database` для других функций среды выполнения, например гибридного хранения конфигурации и бюджетов API-ключей. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4334 -->

### Безопасность и идентификация {#v18-security}

- **Обход вложенных полей CEL**: `recurse(field)` проходит по вложенному полю на любую глубину. Например, правило может проверить каждого актора в цепочке делегирования RFC 8693. Подробнее см. [примеры выражений CEL]({{< link-hextra path="/reference/cel/yaml-and-examples/#authorization" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4365 -->

  ```yaml
  authorization:
    rules:
    - require: 'has(jwt.act) && jwt.act.recurse("act").all(a, a.sub in ["agent-a", "agent-b"])'
  ```

- **Токены GCP в списках учётных данных бэкенда**: Списки учётных данных для аутентификации бэкенда могут получать токен доступа или ID-токен Google Cloud с помощью `credentials[].gcp`, например чтобы отправить токен Google в `Proxy-Authorization`, пока другой метод сохраняет клиентский заголовок `Authorization`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4279 -->

### CLI и веб-интерфейс {#v18-cli-ui}

- **Веб-интерфейс под префиксом пути**: Задайте `ui.basePath`, чтобы разместить веб-интерфейс за обратным прокси, удаляющим префикс, например `/team/agentgateway`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4266 -->
- **Установщик Windows**: Установка в Windows с помощью PowerShell, без Git Bash и других инструментов. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4478 -->

  ```powershell
  irm https://agentgateway.dev/install.ps1 | iex
  ```

- **Отображаемые имена моделей**: Задайте `llm.models[].displayName`, чтобы различать в веб-интерфейсе модели с одинаковым шаблоном, например `*`. Элементы выбора моделей и фрагмент curl также включают заголовки точного совпадения, если выбранная модель их требует. Подробнее см. [запуск веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#client-setup" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4203 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4204 -->
- **API ресурсов конфигурации**: API ресурсов конфигурации описывает JSON-схему каждого вида ресурса, возвращает стабильный, управляемый сервером `uid` для сохранённых ресурсов и поддерживает ресурсы MCP в области конкретной конечной точки с идентификаторами вида `/sales/mcp:crm`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4167 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4464 -->
- **Другие улучшения веб-интерфейса**: Защитные проверки MCP на CEL можно редактировать в веб-интерфейсе; ошибки инструментов MCP отображаются в среде тестирования; ошибки показываются на панели редактора; форма локального ограничения частоты запросов поясняет, что в гибридном режиме ограничения действуют отдельно для каждого экземпляра. Подробнее см. [ограничение частоты запросов]({{< link-hextra path="/documentation/configuration/resiliency/rate-limits/#rate-limit-types" >}}). <!-- ref: https://github.com/agentgateway/agentgateway/pull/4364 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4138 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4324 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4466 -->

## 🐛 Исправления {#v18-fixes}

**Управление трафиком**

- Политики буферизации теперь используют ту же иерархию, что и другие политики трафика, поэтому приоритет настроек буфера определяется наследованием с переопределением. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4491 -->
- Отключение клиента больше не ухудшает оценку работоспособности бэкенда, а работоспособность TCP-соединений определяется ошибками подключения к бэкенду, а не статусом ответа HTTP. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4441 -->
- Пул соединений HBONE больше не попадает во взаимную блокировку, когда параллельные запросы ожидают один и тот же туннель рабочей нагрузки. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4436 -->
- Запросы CONNECT шлюза HBONE теперь могут направляться на имя хоста Kubernetes Service на порту слушателя; для неразрешённых имён хостов по-прежнему возвращается HTTP `400`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4516 -->
- HTTP-запросы, поступающие через внешний туннель TLS CONNECT, теперь сохраняют схему `http` внутреннего слушателя, поэтому динамические бэкенды используют порт `80`, если заголовок Host не содержит порт. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4546 -->
- Передача соединений HTTP/2 больше не вызывает взаимную блокировку, когда ожидающий запрос отменяется в момент передачи соединения пулом. Ранее такая блокировка могла привести к зависанию прокси. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4323 --> <!-- ref: https://github.com/agentgateway/agentgateway/issues/4317 -->
- Запросы с несколькими строками заголовка `Host` теперь возвращают HTTP `400`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4401 -->
- Маршруты и слушатели сопоставляют имена хостов запросов без учёта регистра, а перенаправляемые запросы сохраняют исходный регистр заголовка `Host`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4233 -->
- Если сервер HTTP/2 объявляет меньшее ограничение потоков, чем ожидалось, пул открывает ещё одно соединение вместо постановки следующего запроса в очередь за заполненным соединением. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4273 -->
- Когда балансировка power-of-two-choices переходит к резервному выбору после выборки непригодных конечных точек, она теперь выбирает пригодную активную конечную точку в более поздней группе локальности раньше, чем отклонённую конечную точку в более ранней группе. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4497 -->
- При отключении клиента внешняя обработка теперь отменяет свои выполняющиеся внешние вызовы и прекращает чтение потокового тела ответа бэкенда. Ранее запрос, ожидавший в очереди компонента выбора конечной точки, например в llm-d, удерживал место в очереди до истечения тайм-аута внешнего вызова, а потоковый ответ модели продолжал генерироваться до `max_tokens`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4174 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4285 -->

**LLM**

- Применение ресурса конфигурации `llm.policy` в режиме `hybrid` теперь успешно выполняется, даже если в базовом файле нет раздела `llm` или ресурса `llm.settings`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4492 -->
- При поиске стоимости модели Azure сначала проверяется обслужившая запрос модель из заголовка ответа `x-ms-served-model`, а записи каталога сопоставляются без учёта регистра, в том числе записи без даты версии Azure в конце. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4408 -->
- Потоковые ответы Bedrock Invoke передают число входных, выходных, записанных в кэш и прочитанных из кэша токенов из `amazon-bedrock-invocationMetrics` в метрики использования LLM и расчёт стоимости. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4297 -->
- Запросы Bedrock теперь сохраняют настройку Anthropic `thinking.display` и передают её значение моделям Claude без изменений. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4211 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4459 -->
- При разборе и преобразовании формата ответов Chat Completions без поля `model` верхнего уровня теперь сохраняется модель запроса. Потоковые фрагменты без `model` принимаются, поэтому данные об использовании из последнего фрагмента по-прежнему учитываются. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4181 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4265 -->
- При поиске пользовательского провайдера в каталоге моделей веб-интерфейс использует сначала `custom.providerOverride`, затем имя указанного провайдера и наконец `custom`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4406 -->
- При повторной передаче Messages в Bedrock удаляются блоки `thinking` ассистента с пустым `signature`, чтобы Bedrock не получал некорректное содержимое рассуждений. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4115 -->
- Ответы Mistral с рассуждениями, передающие `message.content` или `delta.content` как части `thinking` и `text`, проходят через Chat Completions без изменений. Преобразованные ответы Messages и Responses сохраняют только текстовые части. Ранее непотоковые ответы завершались ошибкой `502`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/3729 -->
- Настройка схемы бюджетов PostgreSQL использует миграции с рекомендательной блокировкой, поэтому несколько прокси могут запускаться с одной базой бюджетов без конфликтов схемы. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4368 -->
- При переключении провайдера после отказа оценки работоспособности провайдера и конечной точки теперь остаются раздельными, если выбор конечной точки Service или InferencePool завершается ошибкой, в том числе при продолжении маршрутизации инференса после ошибки в режиме fail-open. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4469 -->
- Трафик Realtime WebSocket теперь использует настроенное ограничение буфера ответов при разборе кадров для учёта токенов и выполнения защитных проверок. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4535 -->
- Запросы к провайдеру GitHub Copilot теперь включают заголовок `copilot-integration-id`, который Copilot требует для некоторых моделей, например Gemini. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4499 -->
- Преобразования потоковых ответов LLM могут читать CEL-поля запроса, например `llm.provider`, `llm.requestModel` и `llm.streaming`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4241 -->
- Защитные проверки потоковых ответов продолжают проверять последующие события server-sent events после слишком большого события, а разделённые окончания строк CRLF, LF и CR больше не мешают проверке этих событий. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4502 -->
- При изменении скользящего окна бюджета ключа запоздалые записи использования из старых непересекающихся окон не заменяют сохранённое окно бюджета. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4503 -->

**Эксплуатация**

- Ответы со списком ресурсов конфигурации из файла теперь включают записи `llm.settings` и `mcp.settings` для полей, заданных в файле конфигурации. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4487 -->
- Установки Helm с отключённым сбором нативных гистограмм больше не формируют `scrapeNativeHistograms`, поэтому установка может успешно выполняться с версиями Prometheus Operator до v0.88.0. Ранее установка могла завершиться ошибкой только при включённом PodMonitor. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4370 -->
- В режиме хранения `hybrid` с PostgreSQL запись через API ресурсов больше не зависает примерно на 30 секунд с последующей ошибкой `500` из-за тайм-аута пула после трафика LLM. Обработчик базы журналов запросов больше не блокирует среду выполнения базы данных в ожидании новых записей, а миграции схемы журналов запросов игнорируют `statement_timeout`, заданный на уровне роли. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4398 --> <!-- ref: https://github.com/agentgateway/agentgateway/pull/4448 -->
- В Windows, если `XDG_CONFIG_HOME` не задана, поиск конфигурации теперь определяет домашний каталог по `USERPROFILE` либо по `HOMEDRIVE` вместе с `HOMEPATH`, поэтому файл конфигурации по умолчанию находится без передачи `--config` или `--file`. Agentgateway больше не читает `HOME` в Windows, поэтому `USERPROFILE` имеет приоритет, даже если `HOME` задана. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4264 -->
- Хранилище журналов запросов PostgreSQL теперь заменяет символы NUL в текстовых и JSON-полях на `U+FFFD`, поэтому промпт, ответ модели или пользовательский атрибут больше не вызывает откат всей группы записей. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4274 -->
- Сгенерированный справочник API теперь описывает поля журналов запросов и состояния бюджетов, включая фильтры, итоговые значения аналитики и окна использования бюджета. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4444 -->
- Панель LLM Settings в веб-интерфейсе теперь сохраняет изменения в гибридном режиме. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4374 -->

**MCP**

- Карточки агентов A2A больше не дублируют пути интерфейсов, уже содержащие публичный маршрут шлюза, когда переписывание URL меняет путь бэкенда. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4329 -->
- Устаревшие SSE-запросы `POST` к `/sse` теперь могут заполнять CEL-переменные MCP для политик этапа запроса; нарушения ограничения частоты на этой конечной точке по-прежнему возвращают ошибки HTTP. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4534 -->
- Устаревшие потоки событий Streamable HTTP `GET /mcp` теперь возобновляют сессии MCP с сохранением состояния по закодированному идентификатору сессии, поэтому любая реплика с тем же ключом сессий может обслуживать поток. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4437 -->
- Локальные целевые серверы OpenAPI MCP теперь не проходят проверку конфигурации, если у операции отсутствует `operationId` или используются параметры cookie, вместо ошибки при инициализации инструментов клиентом. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4511 -->
- Целевые серверы OpenAPI MCP теперь формируют список инструментов при загрузке конфигурации; некорректные схемы приводят к ошибке загрузки до того, как клиентские сессии начнут использовать целевой сервер. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4551 -->
- Серверы MCP на основе OpenAPI теперь согласуют версию протокола `initialize`, поддерживающую установление соединения, в том числе для клиентов, запрашивающих `2025-11-25`. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4328 -->

**Безопасность**

- Ключи кэша обмена токенами OAuth теперь включают все поля запроса обмена, поэтому запросы, различающиеся только расположением исходных параметров или параметров цепочки, больше не используют один кэшированный токен. <!-- ref: https://github.com/agentgateway/agentgateway/pull/4468 -->
