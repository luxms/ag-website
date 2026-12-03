---
title: Собственные вебхуки
weight: 50
description: Подключайте собственные серверы вебхуков для расширенных требований безопасности контента.
---

Для требований безопасности контента, выходящих за возможности регулярных выражений и облачных сервисов, подключите собственные серверы вебхуков. Это позволяет применять специализированные ML-модели, собственную логику обнаружения или существующие средства безопасности.

### Сценарии собственных вебхуков {#use-cases-for-custom-webhooks}

- Распознавание именованных сущностей (NER): имён людей, организаций и местоположений.
- Отраслевые требования соответствия (HIPAA, PCI-DSS, GDPR).
- Интеграция с существующими системами DLP или средствами безопасности.
- Собственные ML-модели для выявления контента определённой предметной области.
- Многошаговые процессы проверки.
- Расширенный контекстный анализ.

## Конфигурация {#configuration}

Настройте проверку промптов на вызов своего сервиса вебхуков. Для создания собственного вебхука в Kubernetes используйте руководство [API защитных проверок](https://agentgateway.dev/docs/kubernetes/latest/documentation/llm/guardrails/).

> [!NOTE]
> Для работы без блокировки трафика задайте `webhook.action: audit`. Проверка записывает обнаруженное и передаёт контент без изменений. Подробнее см. [Режим аудита](../overview/#audit).

```yaml
cat <<EOF > config.yaml
# yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
      apiKey: "$OPENAI_API_KEY"
    guardrails:
      request:
      - webhook:
          target:
            host: content-safety-webhook.example.com:8000
      response:
      - webhook:
          target:
            host: content-safety-webhook.example.com:8000
EOF
```

По умолчанию agentgateway вызывает `POST /request` и `POST /response` у назначения вебхука.

## Действия ответа вебхука {#actions}

Вебхук возвращает объект `action`, поля которого определяют обработку контента в agentgateway.

| Действие | Поля объекта `action` | Результат |
| -- | -- | -- |
| Пропустить | Пустой объект или только `reason`. | Контент передаётся без изменений. |
| Замаскировать | `body` и необязательный `reason`. В `body` находятся замаскированные `messages` запроса или `choices` ответа. | Agentgateway заменяет контент замаскированным. |
| Отклонить | `status_code`, `body` и необязательный `reason`. | Agentgateway возвращает клиенту статус и тело. |

Дополнительные поля действия пропуска, например оценка, вызывают ошибку вебхука. Для маскирования поля сообщений, отличные от `role` и `content`, также вызывают ошибку.

Для проверок запроса маскирование заменяет редактируемый текст исходного запроса, если вебхук возвращает столько же сообщений и в том же порядке ролей. В запросе сохраняются вызовы инструментов, их идентификаторы, изображения, `name` и метаданные вроде `cache_control`. Если маскирование добавляет или удаляет сообщение либо меняет его роль, прокси пересобирает запрос по ответу вебхука. При пересборке удаляется нетекстовое содержимое, которого нет в ответе.

Не возвращайте для замаскированного сообщения пустую строку. Некоторые API провайдеров отклоняют пустые блоки текста. Чтобы удалить текст сообщения, верните заполнитель, например `<removed by guardrail>`.

Вебхук получает весь текст сообщения одной строкой. Если маскирование меняет текст, разделённый изображением или другой нетекстовой частью, прокси сохраняет нетекстовую часть и записывает весь замаскированный текст в последний редактируемый текстовый блок.

Возвращайте дополнительные метаданные вне объекта `action`: там agentgateway игнорирует их.

Поле проверки `failureMode` определяет обработку ошибок вебхука:

* При стандартном `failClosed` agentgateway отклоняет запрос со статусом `503` и телом `failed to process LLM request`. Для проверки ответа тело равно `failed to process LLM response`.
* При `failureMode: failOpen` agentgateway передаёт контент без изменений.

Для потокового ответа `failClosed` завершает поток событием ошибки с `Content blocked by guardrail policy`, а не статусом `503`. Режим `failOpen` позволяет потоку продолжиться.

Журнал agentgateway поясняет ошибку. Например:

```console
warn	llm	failed to call prompt guard webhook: data did not match any variant of untagged enum RequestAction at line 1 column 51
```

### Пропуск контента вебхуком {#pass}

Для передачи контента без изменений верните пустой объект `action` (`{"action": {}}`) или включите только поле `reason`:

```json
{
  "action": {
    "reason": "No policy violations found."
  }
}
```

### Отклонение контента вебхуком {#reject}

Для отклонения запроса или ответа вебхук возвращает объект `action` с `status_code` и `body`. Agentgateway возвращает клиенту этот статус и тело вместо исходного запроса или ответа. Настройка `rejection` не применяется к проверке вебхуком.

Например, следующий ответ вебхука отклоняет контент со статусом `451`.

```json
{
  "action": {
    "status_code": 451,
    "body": "Request blocked by content policy.",
    "reason": "Prompt matched a restricted topic."
  }
}
```

| Поле | Описание |
| -- | -- |
| `action.status_code` | Код статуса HTTP, возвращаемый клиенту. |
| `action.body` | Тело ответа клиенту в виде строки. Agentgateway не задаёт `content-type` в ответе об отклонении. |
| `action.reason` | Необязательно. Понятное человеку объяснение решения. Agentgateway не возвращает его клиенту, но его можно добавить в журналы доступа. |

### Отклонение потокового ответа {#reject-stream}

Вебхук ответа проверяет потоковый ответ только при включённых потоковых защитных проверках. Без `streaming: Enabled` agentgateway не вызывает вебхук ответа для запроса с `"stream": true`. Поток передаётся клиенту без проверки ответа, а вебхук запроса по-прежнему вызывается.

Следующая конфигурация включает потоковые проверки и отправляет ответ вебхуку на `localhost:8000`.

```yaml
cat <<EOF > config.yaml
# yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      model: gpt-4o-mini
      apiKey: "$OPENAI_API_KEY"
    guardrails:
      streaming: Enabled
      response:
      - webhook:
          target:
            host: localhost:8000
EOF
```

| Поле | Описание |
| -- | -- |
| `guardrails.streaming` | Задайте `Enabled`, чтобы проверять потоковые ответы. Значение по умолчанию `Disabled` передаёт ответ клиенту без вызова проверок ответа. |
| `guardrails.response[].webhook.target` | Вебхук, проверяющий ответ. |

Если потоковые проверки включены, вебхук получает потоковый текст в том же формате запроса, что и буферизованный ответ.

```json
{"body":{"choices":[{"message":{"role":"assistant","content":"Paris"}}]}}
```

Отклонение завершает поток. Agentgateway не может вернуть `status_code` из ответа вебхука, поскольку клиент уже получил код `200`. Вместо этого agentgateway отправляет последнее событие с ошибкой и сообщением из `body` вебхука. Поток завершается без `data: [DONE]`. Отклонённый текст не доходит до клиента.

```sh
curl -s -N localhost:4000/v1/chat/completions -H 'content-type: application/json' \
  -d '{"model":"gpt-4o-mini","stream":true,"messages":[{"role":"user","content":"What is the capital of France? Answer in one word."}]}'
```

Пример вывода, если вебхук отклоняет запрос с `body` равным `Response blocked by content policy.`:

```console
data: {"error":{"type":"guardrail_blocked","code":"guardrail_intervention","message":"Response blocked by content policy."}}
```

Маскирование в ответе вебхука не применяется к потоковому ответу. См. [«Потоковые защитные проверки»]({{< link-hextra path="/documentation/llm/prompt-guards/overview/#streaming-guardrails" >}}).

## Настройка политик бэкенда вебхука {#configure-webhook-backend-policies}

Настройте TLS, аутентификацию и параметры подключения к вебхуку политиками бэкенда в `target.policies`. Поддерживаются `backendTLS`, `backendAuth`, `backendTunnel`, `http` (например `requestTimeout`), `tcp` (например `connectTimeout`), `requestHeaderModifier` и `transformations`. Все поля описаны в [схеме конфигурации]({{< link-hextra path="/reference/configuration/schema/" >}}).

Значение `host` с `https://` включает TLS бэкенда с системным набором доверенных сертификатов на порту 443, если URL не задаёт другой порт. Настройте `target.policies.backendTLS`, если вебхуку нужен собственный набор доверия, взаимный TLS, переопределение имени сервера или ослабленные проверки сертификатов.

```yaml
cat <<EOF > config.yaml
# yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
      apiKey: "$OPENAI_API_KEY"
    guardrails:
      request:
      - webhook:
          target:
            host: https://content-safety-webhook.example.com
            policies:
              backendTLS:
                root: ./certs/root-cert.pem
      response:
      - webhook:
          target:
            host: https://content-safety-webhook.example.com
            policies:
              backendTLS:
                root: ./certs/root-cert.pem
EOF
```

| Параметр | Описание |
| -- | -- |
| `target.host` | Назначение вебхука в виде `host:port` или URL со схемой `http://` либо `https://` без пути. |
| `target.policies` | Политики бэкенда для соединения с вебхуком. |
| `target.policies.backendTLS` | Настройки TLS соединения с вебхуком. Для хоста `https://` не задавайте поле, чтобы использовать системный набор доверия. |

## Настройка тайм-аута вебхука {#configure-a-webhook-timeout}

По умолчанию тайм-аут вызова вебхука равен 10 секундам. Для изменения у непосредственно заданного назначения установите `target.policies.http.requestTimeout`.

```yaml
cat <<EOF > config.yaml
# yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
      apiKey: "$OPENAI_API_KEY"
    guardrails:
      request:
      - webhook:
          target:
            host: content-safety-webhook.example.com:8000
            policies:
              http:
                requestTimeout: "35s"
          failureMode: failClosed
      response:
      - webhook:
          target:
            host: content-safety-webhook.example.com:8000
            policies:
              http:
                requestTimeout: "35s"
          failureMode: failClosed
EOF
```

Для общего тайм-аута нескольких проверок определите именованный бэкенд с `requestTimeout` и ссылайтесь на него из проверок запросов и ответов.

```yaml
cat <<EOF > config.yaml
# yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
backends:
- name: content-safety-webhook
  host: content-safety-webhook.example.com:8000
  policies:
    http:
      requestTimeout: "35s"
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
      apiKey: "$OPENAI_API_KEY"
    guardrails:
      request:
      - webhook:
          target:
            backend: /content-safety-webhook
          failureMode: failClosed
      response:
      - webhook:
          target:
            backend: /content-safety-webhook
          failureMode: failClosed
EOF
```

Ссылка на бэкенд имеет вид `<namespace>/<name>`. У локально определённых бэкендов нет пространства имён, поэтому ссылка начинается с `/`.

Тайм-аут действует отдельно на каждый вызов вебхука. Проверки запроса и ответа получают каждая свой тайм-аут. Истечение тайм-аута считается сбоем вебхука. По умолчанию `failureMode` равен `failClosed` и запрос отклоняется с кодом `503`, даже при `action: audit`. Измените `failureMode` на `failOpen`, чтобы пропускать запрос при истечении тайм-аута или другом сбое вебхука.

> [!NOTE]
> Поле `host` вебхука без схемы `http://` или `https://` должно содержать порт. Со схемой по умолчанию используется 80 для `http://` и 443 для `https://`. Хост должен быть доступен прокси, например `localhost:8000` для вебхука рядом с прокси.

## DeepKeep

[DeepKeep](https://www.deepkeep.ai/) публикует адаптер вебхуков для подключения agentgateway к своему AI Firewall. Настройку см. в разделе [DeepKeep]({{< link-hextra path="/integrations/llm/guardrails/deepkeep/" >}}).

## Настройка пути и заголовков запроса {#customize-the-request-path-and-headers}

Используйте поле `headers`, чтобы задавать заголовки исходящего запроса вебхука через [выражения CEL]({{< link-hextra path="/reference/cel/" >}}). Задайте его, если сервис вебхуков содержит другие конечные точки и не может отдать корневой путь API защитных проверок, либо для передачи контекста, например утверждений JWT.

Ключи — обычные имена заголовков или псевдозаголовки `:path`, `:method` и `:authority`. Поле `:path` переопределяет стандартный путь `/request` или `/response`.

Выражения вычисляются относительно исходного клиентского запроса, а не запроса вебхука. Поэтому `request.*`, `jwt.*` и `llmRequest.*` относятся к запросу клиента шлюзу.

```yaml
cat <<EOF > config.yaml
# yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
      apiKey: "$OPENAI_API_KEY"
    guardrails:
      request:
      - webhook:
          target:
            host: content-safety-webhook.example.com:8000
          headers:
            ":path": '"/api/guardrails/request"'
            x-user: jwt.sub
            x-tenant: request.headers["x-tenant"]
            x-model: llmRequest.model
EOF
```

| Параметр | Описание |
| -- | -- |
| `headers` | Отображение имён заголовков или псевдозаголовков `:path`, `:method` и `:authority` в выражения CEL. Каждое вычисляется относительно исходного запроса клиента. |
| `:path` | Заменяет стандартный путь `/request` или `/response`, отправляемый вебхуку. Сервис должен обслуживать заданный путь. Значение — выражение CEL, поэтому литерал пути задаётся строкой в кавычках внутри одинарных кавычек, например `'"/api/guardrails/request"'`. |

> [!NOTE]
> Если выражение нельзя вычислить, например `jwt.sub` без JWT, заголовок опускается, а запрос не завершается ошибкой. Неудачное вычисление `:path` сохраняет стандартный путь `/request` или `/response`. Переменные `llmRequest.*` доступны только вебхукам этапа запроса.
