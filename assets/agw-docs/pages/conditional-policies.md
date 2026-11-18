## Условные политики {#conditional-policies}

Обычно политика применяет одинаковую конфигурацию ко всем запросам своего маршрута. Условное выполнение позволяет задать в поле `conditional` список вариантов политики. У каждого варианта есть выражение {{< gloss "CEL (Common Expression Language)" >}}CEL{{< /gloss >}}, определяющее его применение. Для каждого запроса agentgateway проверяет записи по порядку и запускает первый вариант, чьё выражение возвращает `true`.

Типовой сценарий — выбор одного из двух внешних серверов авторизации по запросу. Например, административные пути можно направлять на сервер с более строгими правилами, а остальные — на обычный.

Условное выполнение поддерживают следующие политики:

- Внешняя авторизация (`extAuth`).
- Внешняя обработка (`extProc`).
- Ограничение частоты запросов (`rateLimit`).
- Преобразования (`transformation`).
- Прямой ответ (`directResponse`).

Синтаксис выражений для полей `condition` см. в [справочнике выражений CEL]({{< link-hextra path="/reference/cel" >}}).

### Работа условного выполнения {#how-it-works}

- **Используется первое совпадение.** Agentgateway проверяет записи `conditional` в заданном порядке и запускает первый вариант, чьё `condition` возвращает `true`. Последующие записи не проверяются.
- **Необязательный резервный вариант.** Запись без `condition` — безусловный резервный вариант. Он может быть только один и должен находиться в конце списка. Если нет совпадений и резервного варианта, политика не выполняется для запроса.
- **Несовместимость с обычной формой.** Для одной политики задавайте либо поля верхнего уровня, либо список `conditional`, но не оба варианта одновременно.
- **Ограничения.** {{< conditional-text include-if="kubernetes" >}}Список `conditional` содержит от 1 до 16 записей.{{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}Список `conditional` содержит от 1 до 64 записей.{{< /conditional-text >}}

### Примеры {#examples}

Следующие примеры показывают работу условных политик. Условное выполнение одинаково для всех поддерживаемых политик. Для каждого типа приведён один вариант конфигурации.

#### Несколько серверов внешней авторизации {#example-extauth}

Выбирайте один из двух серверов внешней авторизации по пути запроса. Пути, начинающиеся с `/admin`, направляются серверу с более строгими правилами. Резервная запись обрабатывает остальные запросы.

{{< conditional-text include-if="standalone" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8000
  policies:
    extAuthz:
      conditional:
      # Admin paths go to the stricter authorization server.
      - condition: request.path.startsWith("/admin")
        host: localhost:9000
        protocol:
          grpc: {}
        failureMode: deny
      # Fallback for every other request. No condition, must be last.
      - host: localhost:9001
        protocol:
          grpc: {}
        failureMode: deny
```
{{< /conditional-text >}}

{{< conditional-text include-if="kubernetes" >}}
```yaml
apiVersion: agentgateway.dev/v1alpha1
kind: AgentgatewayPolicy
metadata:
  name: conditional-extauth
  namespace: default
spec:
  targetRefs:
  - group: gateway.networking.k8s.io
    kind: HTTPRoute
    name: my-route
  traffic:
    extAuth:
      conditional:
      # Admin paths go to the stricter authorization server.
      - condition: request.path.startsWith("/admin")
        policy:
          backendRef:
            name: auth-strict
            port: 9000
          grpc: {}
          failureMode: FailClosed
      # Fallback for every other request. No condition, must be last.
      - policy:
          backendRef:
            name: auth-standard
            port: 9000
          grpc: {}
          failureMode: FailClosed
```
{{< /conditional-text >}}

#### Разные ограничения частоты запросов {#example-ratelimit}

Примените более строгое ограничение к запросам записи и менее строгое — к остальному трафику.

{{< conditional-text include-if="standalone" >}}
```yaml
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8000
  policies:
    localRateLimit:
      conditional:
      - condition: request.method == "POST" || request.method == "PUT" || request.method == "DELETE"
        maxTokens: 10
        tokensPerFill: 10
        fillInterval: 1m
        type: requests
      - maxTokens: 100
        tokensPerFill: 100
        fillInterval: 1m
        type: requests
```
{{< /conditional-text >}}

{{< conditional-text include-if="kubernetes" >}}
```yaml
apiVersion: agentgateway.dev/v1alpha1
kind: AgentgatewayPolicy
metadata:
  name: conditional-ratelimit
  namespace: default
spec:
  targetRefs:
  - group: gateway.networking.k8s.io
    kind: HTTPRoute
    name: my-route
  traffic:
    rateLimit:
      conditional:
      - condition: request.method == "POST" || request.method == "PUT" || request.method == "DELETE"
        policy:
          local:
          - requests: 10
            unit: Minutes
      - policy:
          local:
          - requests: 100
            unit: Minutes
```
{{< /conditional-text >}}

#### Преобразование внутреннего трафика {#example-transformation}

Добавляйте заголовок трассировки, если запрос содержит `x-internal: true`. Без резервной записи agentgateway пропускает преобразование остальных запросов.

{{< conditional-text include-if="standalone" >}}
```yaml
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8000
  policies:
    transformations:
      conditional:
      - condition: request.headers["x-internal"] == "true"
        request:
          add:
            x-trace-source: '"internal"'
```
{{< /conditional-text >}}

{{< conditional-text include-if="kubernetes" >}}
```yaml
apiVersion: agentgateway.dev/v1alpha1
kind: AgentgatewayPolicy
metadata:
  name: conditional-transform
  namespace: default
spec:
  targetRefs:
  - group: gateway.networking.k8s.io
    kind: HTTPRoute
    name: my-route
  traffic:
    transformation:
      conditional:
      - condition: request.headers["x-internal"] == "true"
        policy:
          request:
            add:
            - name: x-trace-source
              value: '"internal"'
```
{{< /conditional-text >}}

#### Фильтрация чатов LLM через extproc {#example-extproc}

Передавайте запросы по путям, начинающимся с `/v1/chat`, внешнему процессору. Остальные запросы обходят его.

{{< conditional-text include-if="standalone" >}}
```yaml
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8000
  policies:
    extProc:
      conditional:
      - condition: request.path.startsWith("/v1/chat")
        host: localhost:9100
        failureMode: failClosed
```
{{< /conditional-text >}}

{{< conditional-text include-if="kubernetes" >}}
```yaml
apiVersion: agentgateway.dev/v1alpha1
kind: AgentgatewayPolicy
metadata:
  name: conditional-extproc
  namespace: default
spec:
  targetRefs:
  - group: gateway.networking.k8s.io
    kind: HTTPRoute
    name: my-route
  traffic:
    extProc:
      conditional:
      - condition: request.path.startsWith("/v1/chat")
        policy:
          backendRef:
            name: content-filter
            port: 9100
```
{{< /conditional-text >}}

#### Прямой ответ для устаревших путей {#example-direct-response}

Возвращайте `410 Gone` для путей, начинающихся с `/v0/`. Остальные запросы передаются бэкенду.

{{< conditional-text include-if="standalone" >}}
```yaml
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8000
  policies:
    directResponse:
      conditional:
      - condition: request.path.startsWith("/v0/")
        status: 410
        body: "This API version is no longer available. Use /v1/."
```
{{< /conditional-text >}}

{{< conditional-text include-if="kubernetes" >}}
```yaml
apiVersion: agentgateway.dev/v1alpha1
kind: AgentgatewayPolicy
metadata:
  name: conditional-direct-response
  namespace: default
spec:
  targetRefs:
  - group: gateway.networking.k8s.io
    kind: HTTPRoute
    name: my-route
  traffic:
    directResponse:
      conditional:
      - condition: request.path.startsWith("/v0/")
        policy:
          status: 410
          body: "This API version is no longer available. Use /v1/."
```
{{< /conditional-text >}}
