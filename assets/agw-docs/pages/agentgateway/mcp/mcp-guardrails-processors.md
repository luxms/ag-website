Используйте процессоры защитных правил ({{< conditional-text include-if="kubernetes" >}}`backend.mcp.guardrails`{{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}`mcpGuardrails`{{< /conditional-text >}}) для проверки, изменения или отклонения запросов и ответов Model Context Protocol (MCP). Опишите обработчики выражениями Common Expression Language (CEL), которые выполняет agentgateway, или используйте внешний gRPC-сервер, реализующий ExtMCP.

Это один из трёх способов фильтрации MCP-трафика. Сравнение с условиями целей и авторизацией MCP приведено в разделе [О защитных проверках MCP]({{< link-hextra path="/documentation/mcp/guardrails/about" >}}).

## Об обработчиках защитных проверок {#about-guardrail-processors}

{{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} поддерживает {{< conditional-text include-if="kubernetes" >}}[внешнюю авторизацию]({{< link-hextra path="/documentation/security/extauth/basic" >}}){{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[внешнюю авторизацию]({{< link-hextra path="/documentation/configuration/security/authorization/external-authz" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[внешнюю авторизацию]({{< link-hextra path="/documentation/configuration/security/external-authz" >}}){{< /version >}}{{< /conditional-text >}} и {{< conditional-text include-if="kubernetes" >}}[внешнюю обработку (ExtProc)]({{< link-hextra path="/documentation/traffic-management/extproc" >}}){{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}[внешнюю обработку (ExtProc)]({{< link-hextra path="/documentation/configuration/traffic-management/extproc" >}}){{< /conditional-text >}} HTTP-трафика. Эти интеграции требуют от внешнего сервера сборки HTTP-тела, разбора JSON-RPC и обработки формата сообщений MCP.

Обработчики защитных проверок напрямую получают имя метода MCP, цель и параметры запроса либо результат ответа. Они оценивают доступ к инструментам, промптам и ресурсам без разбора исходного HTTP.

Типовые сценарии:

* Отклонение запросов `tools/call` по имени инструмента, аргументам или удостоверению клиента.
* Маскирование конфиденциальных данных в аргументах до передачи серверу MCP или в результатах до передачи клиенту.
* Изменение ответов `tools/list`, например добавление пояснений к описаниям инструментов.
* Централизация логики политик MCP в уже используемом внешнем сервисе.

## Типы обработчиков {#processor-types}

Настройте проверки как упорядоченный список обработчиков. Каждый обрабатывает выбранные методы MCP и относится к одному из типов:

| Обработчик | {{< conditional-text include-if="kubernetes" >}}Поле{{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}`kind`{{< /conditional-text >}} | Где выполняется | Назначение |
|-----------|------|---------------|-----------|
| Выражение CEL | `expression` | В прокси agentgateway | Отклонение вызова по условию или изменение параметров запроса либо результата ответа. Дополнительный сервис не нужен. |
| Удалённый (ExtMCP) | `remote` | На развёрнутом вами внешнем gRPC-сервере | Обращение к другим системам, проверки с состоянием или логика политик на выбранном вами языке. |

Оба типа можно объединить в одной политике. Например, сначала отклонять запрещённые вызовы через CEL, а затем выполнять более затратные проверки удалённым обработчиком.

## Как это работает {#how-it-works}

Для каждого настроенного метода MCP обработчики выполняются на этапе запроса, ответа или на обоих.

Для методов, отличных от `tools/call`, отказ возвращает ошибку JSON-RPC. Для `tools/call` отказ возвращает результат инструмента с `isError: true`, кроме внутренних ошибок. Подробнее см. [Коды ошибок](#error-codes).

Следующая схема показывает удалённый обработчик. Выражение CEL работает по той же схеме, но agentgateway вычисляет его внутри процесса, не вызывая внешний сервер.

```mermaid
sequenceDiagram
    autonumber
    participant Client as MCP client
    participant AGW as agentgateway
    participant Ext as ExtMCP server
    participant MCP as MCP backend
    Client->>AGW: tools/call (JSON-RPC)
    AGW->>Ext: CheckRequest (method, tool, params, headers)
    alt Request denied
        Ext-->>AGW: AuthorizationError
        AGW-->>Client: Denied response
    else Request passed or mutated
        Ext-->>AGW: Pass request or return mutated params
        AGW->>MCP: Forward request
        MCP-->>AGW: Result
        AGW->>Ext: CheckResponse (result)
        alt Response denied
            Ext-->>AGW: AuthorizationError
            AGW-->>Client: Denied response
        else Response passed or mutated
            Ext-->>AGW: Pass or return mutated response
            AGW-->>Client: Result
        end
    end
```

Для каждого вызова обработчик возвращает один из трёх результатов:

* **Пропуск**: запрос или ответ разрешён без изменений.
* **Изменение**: замена JSON-RPC `params` на этапе запроса или `result` на этапе ответа перед пересылкой agentgateway.
* **Отказ**: возврат ошибки клиенту на любом этапе.

### Граница доверия при изменении запроса {#request-mutation-trust-boundary}

Считайте обработчики, способные менять JSON-RPC `params`, доверенными компонентами. Они могут изменить отправляемый запрос, но не выбранный бэкенд.

Для `tools/call`, `prompts/get` и `resources/read` agentgateway выбирает бэкенд и разрешает запрошенное имя или URI до запуска обработчиков. Авторизация MCP проверяет исходный бэкенд и разрешённый идентификатор после разрешения запроса обработчиками. Изменение идентификатора не вызывает повторного разрешения или обновления контекста авторизации.

Для авторизации изменённого идентификатора или параметров добавьте проверяющий обработчик после последнего изменяющего обработчика. Либо выполните проверку внутри последнего изменяющего обработчика.

## Конфигурация {#configuration}

Эта политика сначала отклоняет вызовы `delete_records` через CEL, затем отправляет вызовы инструментов и получение их списков удалённому серверу ExtMCP.

{{< conditional-text include-if="kubernetes" >}}
```yaml
apiVersion: {{< reuse "agw-docs/snippets/api-version.md" >}}
kind: {{< reuse "agw-docs/snippets/policy.md" >}}
metadata:
  name: mcp-guardrails
spec:
  targetRefs:
    - group: {{< reuse "agw-docs/snippets/group.md" >}}
      kind: {{< reuse "agw-docs/snippets/backend.md" >}}
      name: mcp-backend
  backend:
    mcp:
      guardrails:
        processors:
        - expression:
            condition: mcp.params.name == "delete_records"
            reject: "delete_records is not available through this gateway"
          methods:
            tools/call: Request
        - remote:
            backendRef:
              name: ext-mcp
              port: 4445
            failureMode: FailClosed
          methods:
            tools/call: Request
            tools/list: Response
```
{{< /conditional-text >}}
{{< conditional-text include-if="standalone" >}}
```yaml
mcpGuardrails:
  processors:
  - kind: expression
    condition: mcp.params.name == "delete_records"
    reject: "delete_records is not available through this gateway"
    methods:
      tools/call: request
  - kind: remote
    host: "localhost:9001"
    failureMode: failClosed
    methods:
      tools/call: request
      tools/list: response
```
{{< /conditional-text >}}

Каждый обработчик использует карту `methods` для выбора методов MCP и этапов. Остальные параметры зависят от типа.

### Обработчики выражений CEL {#expression}

Обработчик CEL вычисляет необязательное условие. Задайте ровно одно действие: `reject` или `transform`.

| Параметр | Описание |
|---------|-------------|
| `condition` | Необязательное логическое выражение CEL. При `false` сообщение пропускается без изменений. Если не задано, действие применяется ко всем совпавшим методам. |
| `reject` | Сообщение отказа. Возвращается как текст ошибки инструмента для `tools/call` или как сообщение ошибки JSON-RPC для остальных методов. |
| `transform` | Выражение CEL, возвращающее замену тела: `mcp.params` на этапе запроса или `mcp.result` на этапе ответа. Используйте `merge` для сохранения остальных полей. Возврат `null` оставляет тело без изменений. |

Обработчики выражений читают обычные переменные политик MCP, например `request`, `jwt`, `mcp.methodName` и `mcp.tool`, а также следующие переменные содержимого:

| Переменная | Этап | Описание |
|----------|-------|-------------|
| `mcp.params` | Запрос | Объект `params` текущего запроса MCP. Для `tools/call` поле `mcp.params.name` — разрешённое имя инструмента, отправляемое цели без префикса её имени. |
| `mcp.result` | Ответ | Объект `result` текущего ответа MCP. |

Перед чтением необязательных полей проверяйте их через `has()`. Отсутствующее поле может вызвать ошибку вычисления.

Обработчики идут по порядку, и каждый видит изменения предыдущих. Чтобы правило отказа видело исходный запрос, поместите его до обработчиков, маскирующих те же поля.

Используйте `regexReplace` для замены первого совпадения регулярного выражения или `regexReplaceAll` для всех непересекающихся совпадений. Оба поддерживают группы захвата в замене, например `$1`. Полный список функций см. в [справочнике CEL]({{< link-hextra path="/reference/cel/variables/#functions-policy-all" >}}).

При ошибке обработчики выражений запрещают вызов и не поддерживают `failureMode`. Если выражение не вычисляется или преобразование возвращает недопустимое сообщение MCP, agentgateway отклоняет вызов с внутренней ошибкой.

{{< conditional-text include-if="kubernetes" >}}
#### Проверка в Kubernetes {#expression-validation}

API-сервер обеспечивает следующие требования:

* Каждый обработчик задаёт ровно одно из `remote` или `expression`.
* Каждый обработчик выражения задаёт ровно одно из `reject` или `transform`.
* Сообщение `reject` содержит от 1 до 4096 символов.
* Каждый обработчик задаёт непустую карту `methods`.

Недопустимый синтаксис CEL может создать условие политики с `type: Accepted`, `status: "True"` и `reason: PartiallyValid`. Проверьте причину и сообщение условия: они указывают ошибочное выражение. Вызов, вычисляющий его, отклоняется.
{{< /conditional-text >}}

### Удалённые обработчики {#remote}

Удалённый обработчик вызывает внешний gRPC-сервер с [протоколом ExtMCP](https://github.com/agentgateway/agentgateway/blob/main/crates/protos/proto/ext_mcp.proto). ExtMCP следует модели фильтра Envoy `ext_authz`. Сервер получает имя метода MCP, цель, параметры запроса или результат ответа и выбранные заголовки запроса.

* **Сервер ExtMCP**: ссылка {{< conditional-text include-if="kubernetes" >}}`remote.backendRef` или `remote.url`{{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}`remote`, например `host`{{< /conditional-text >}}, указывает gRPC-сервер обработчика.{{< conditional-text include-if="kubernetes" >}} Задайте ровно одну. `url` не должен содержать путь, а URL `https` включает TLS.{{< /conditional-text >}}
* **Режим ошибки**: параметр `failureMode` определяет поведение при недоступности сервера или ошибке. См. [Режимы ошибок](#failure-modes).

### Методы {#methods}

Ключи карты `methods` — имена методов JSON-RPC из [спецификации MCP](https://modelcontextprotocol.io/specification), например `tools/call`, `tools/list`, `prompts/get` и `resources/read`. Каждый ключ задаёт этап выполнения обработчика для метода.

Ключи могут быть точными (`tools/call`), с префиксной подстановкой (`tools/*`), с суффиксной подстановкой (`*/list`) или `*` для всех методов. Побеждает самое конкретное совпадение. Методы без совпадения, включая неизвестные, обходят обработчик.

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
Обработчики этапа запроса также выполняются для методов задач `tasks/get`, `tasks/update` и `tasks/cancel`. Чтобы охватить все три метода, используйте префиксную подстановку `tasks/*`. Например, обработчик этапа запроса для `tasks/*` может проверять данные, которые клиент передаёт выполняемой задаче в запросе `tasks/update`. Обработчик получает идентификатор задачи без префикса с именем цели.
{{< /version >}}

### Этапы {#phases}

Задайте этап каждого метода, определяющий время запуска обработчика.

| Этап | Значение Kubernetes | Значение автономного режима | Когда выполняется |
|-------|------------------|------------------|---------------------------|
| Выключен | `Off` | `off` | Никогда. Метод обходит обработчик. |
| Запрос | `Request` | `request` | До передачи запроса бэкенду MCP. Для проверки или изменения входящего вызова. |
| Ответ | `Response` | `response` | После получения результата от бэкенда MCP. Для фильтрации или изменения ответа. |
| Полный | `Full` | `full` | На этапах запроса и ответа. |

### Режимы ошибок {#failure-modes}

Параметр `failureMode` удалённого обработчика определяет поведение при недоступности сервера или ошибке.

| Поведение | Значение Kubernetes | Значение автономного режима | Описание |
|----------|------------------|------------------|-------------|
| Запрет при ошибке (по умолчанию) | `FailClosed` | `failClosed` | Отклонить запрос. Используйте, если сервер политик должен разрешать каждый вызов. |
| Пропуск при ошибке | `FailOpen` | `failOpen` | Разрешить запрос. Используйте, если доступность важнее строгого применения политики. |

### Тайм-ауты {#timeouts}

Agentgateway ждёт ответ удалённого обработчика около 10 секунд. Если обработчик не отвечает вовремя, он считается недоступным. Дальнейшее поведение определяет [режим обработки ошибок](#failure-modes). В режиме запрета при ошибке вызов завершается внутренней ошибкой. В режиме пропуска при ошибке вызов продолжается.

{{< conditional-text include-if="standalone" >}}
Чтобы сократить ожидание, задайте у обработчика `policies.http.requestTimeout`.

```yaml
mcpGuardrails:
  processors:
  - kind: remote
    host: "localhost:9001"
    failureMode: failClosed
    # Give up on the policy server after 1 second
    policies:
      http:
        requestTimeout: 1s
    methods:
      tools/call: request
```
{{< /conditional-text >}}

### Порядок и мультиплексирование {#ordering-and-multiplexing}

При проектировании политики учитывайте следующее:

* Аутентификация MCP выполняется до обработчиков этапа запроса. Agentgateway не повторяет её после изменения запроса.
* Обработчики выполняются по порядку. Первый отказ прерывает цепочку.
* Обработчики этапа запроса выполняются до авторизации MCP. При отклонении вызова обработчиком авторизация для него не запускается.
* Обработчики этапа запроса получают имена инструментов и промптов без префикса цели. Имя цели передаётся отдельно.
* Для методов рассылки, например `tools/list`, этап запроса выполняется один раз до обращения к целям. Этап ответа выполняется один раз над объединённым результатом после удаления запрещённых элементов авторизацией MCP. Мультиплексированные имена включают префикс цели, например `everything_echo`.

### Коды ошибок {#error-codes}

При отказе обработчика agentgateway возвращает клиенту ошибку JSON-RPC. Отклоняющее выражение CEL возвращает код `-32001`, как и удалённый `PERMISSION_DENIED`. Для удалённого обработчика код авторизации сервера сопоставляется с кодом JSON-RPC:

| Код ExtMCP | Код JSON-RPC |
|-------------|---------------|
| `PERMISSION_DENIED` | `-32001` |
| `RESOURCE_EXHAUSTED` | `-32003` |
| `INVALID` | Недопустимый запрос |
| `UNKNOWN` | Внутренняя ошибка |

Поле ошибки `message` берётся из настройки `reject` обработчика CEL или поля `reason` удалённого сервера.

Удалённый сервер также может задать `mcp_error` как значение JSON для поля ошибки `data`. Эти данные не меняют код или сообщение. Недопустимый JSON игнорируется.

Для `tools/call` таблица применяется только к `UNKNOWN` и внутренним сбоям: например ошибке CEL или недоступности удалённого сервера в режиме запрета при ошибке.

Остальные отказы `tools/call` возвращают HTTP 200 с результатом инструмента, содержащим `isError: true` и сообщение отказа, без `mcp_error`. Для других методов MCP таблица применяется ко всем кодам.
