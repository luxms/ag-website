Записывайте трассировку отдельного запроса при обработке автономным экземпляром agentgateway с помощью `agctl proxy trace`.

## Обзор {#about}

`agctl proxy trace` подключается к административной конечной точке agentgateway `/debug/trace` и показывает последовательность обработки следующего поступившего запроса. Трассировка содержит выбранный маршрут, применённые политики, выбранный бэкенд и статус ответа. Она помогает понять, почему запрос подошёл или не подошёл маршруту, почему применилась или не применилась политика и откуда взялся неожиданный статус ответа.

```mermaid
flowchart LR
    A[client] -->|:3000| B[agentgateway]
    B -->|:8000| C[httpbin]
    B -.->|/debug/trace SSE| D[agctl proxy trace --local]
```

`agctl proxy trace` поддерживает два режима:

* **Режим отправки (inject)**: включает трассировку и сам отправляет запрос через то же перенаправление порта. Хост из URL задаёт заголовок `Host`, но не используется для разрешения DNS.

  ```sh
  agctl proxy trace gateway/<name> --port <listener> -- <url>
  ```

* **Режим наблюдения (watch)**: ожидает следующий запрос к прокси и трассирует его. Отправьте запрос из любого клиента.

  ```sh
  agctl proxy trace gateway/<name>
  ```

## Перед началом {#before-you-begin}

* [Установите agctl]({{< link-hextra path="/documentation/operations/agctl" >}}).
* Установите [исполняемый файл agentgateway]({{< link-hextra path="/documentation/quickstart/" >}}) и подготовьте `config.yaml`. Примеры этого руководства используют [быстрый старт для обычного HTTP]({{< link-hextra path="/documentation/quickstart/non-agentic-http" >}}) с agentgateway на `:3000` и передачей запросов в httpbin на `:8000`.

Если среда ещё не настроена, для примеров руководства подойдёт следующий минимальный `config.yaml`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
    protocol: HTTP
routes:
- name: httpbin
  backends:
  - host: 127.0.0.1:8000
```

## Запуск agentgateway {#start-agentgateway}

В одном терминале запустите agentgateway с файлом конфигурации.

```sh
agentgateway -f config.yaml
```

Найдите строку журнала, подтверждающую, что административный сервер слушает порт `15000`.

```
info  app  serving UI at http://localhost:15000/ui
info  proxy::gateway  started bind  bind="bind/3000"
```

## Трассировка запроса другого клиента (режим watch) {#trace-a-request-from-another-client-watch-mode}

После запуска agentgateway выполните трассировку запроса другого клиента.

1. Во втором терминале на хосте agentgateway запустите наблюдение.

   ```sh
   agctl proxy trace --local --raw
   ```

2. В третьем терминале отправьте запрос в agentgateway.

   ```sh
   curl http://127.0.0.1:3000/headers
   ```

3. В терминале наблюдения изучите JSON-вывод трассировки запроса, например следующий.

   ```json
   {"eventStart":null,"eventEnd":3,"severity":"info","message":{"type":"requestStarted"}}
   {"eventStart":null,"eventEnd":462,"severity":"info","message":{"type":"requestSnapshot","stage":"initial request","requestState":{"request":{"method":"GET","uri":"http://127.0.0.1:3000/headers","path":"/headers","host":"127.0.0.1:3000",...},"env":{},"source":{"address":"::1","port":50946,...}}}}
   {"eventStart":null,"eventEnd":484,"severity":"info","message":{"type":"policySelection","phase":"gateway","effectivePolicy":{...}}}
   {"eventStart":null,"eventEnd":499,"severity":"info","message":{"type":"requestSnapshot","stage":"gateway policies","requestState":{...}}}
   {"eventStart":null,"eventEnd":507,"severity":"info","message":{"type":"routeSelection","selectedRoute":"default/default/bind/3000/listener0/default/httpbin","evaluatedRoutes":["default/default/bind/3000/listener0/default/httpbin"]}}
   {"eventStart":null,"eventEnd":522,"severity":"info","message":{"type":"policySelection","phase":"route","effectivePolicy":{...}}}
   {"eventStart":null,"eventEnd":537,"severity":"info","message":{"type":"requestSnapshot","stage":"route policies","requestState":{...}}}
   {"eventStart":null,"eventEnd":550,"severity":"info","message":{"type":"policySelection","phase":"backend","effectivePolicy":{...}}}
   {"eventStart":null,"eventEnd":1440,"severity":"info","message":{"type":"requestSnapshot","stage":"final request","requestState":{...,"backend":{"name":"default/default/bind/3000/listener0/default/httpbin/backend0","type":"static","protocol":"http"}}}}
   {"eventStart":null,"eventEnd":1457,"severity":"info","message":{"type":"backendCallStart","target":"127.0.0.1:8000"}}
   {"eventStart":null,"eventEnd":3080,"severity":"info","message":{"type":"bodySnapshot","stage":"final request","body":""}}
   {"eventStart":1470,"eventEnd":4890,"severity":"info","message":{"type":"backendCallResult","status":200,"error":null}}
   {"eventStart":null,"eventEnd":4905,"severity":"info","message":{"type":"responseSnapshot","stage":"raw response","requestState":{"response":{"code":200,...},"proxy":{"requestProcessingDuration":"0.001454916s","upstreamDuration":"0.003417333s"},"env":{}}}}
   {"eventStart":null,"eventEnd":4921,"severity":"info","message":{"type":"responseSnapshot","stage":"backend response ready","requestState":{"response":{"code":200,...}}}}
   {"eventStart":null,"eventEnd":4933,"severity":"info","message":{"type":"responseSnapshot","stage":"final response","requestState":{"response":{"code":200,...}}}}
   {"eventStart":null,"eventEnd":5300,"severity":"info","message":{"type":"bodySnapshot","stage":"response","body":"PCFET0NUWVBFIEhUTUw+Cjxod...(base64, truncated)"}}
   {"eventStart":null,"eventEnd":5305,"severity":"info","message":{"type":"requestFinished"}}
   ```

Трассировка записывает следующие события для каждого запроса. Некоторые зависят от сборки и настроенных политик, поэтому конкретная трассировка может содержать не все строки.

| Тип события | Этап | Значение |
| -- | -- | -- |
| `requestStarted` | &mdash; | Прокси принял новый запрос. |
| `requestSnapshot` | `initial request` | Запрос в исходном виде, до обработки. |
| `policySelection` | &mdash; | Итоговая объединённая политика запроса. Новые сборки выводят её один раз для каждого этапа (`gateway`, `route` и `backend`). |
| `requestSnapshot` | `gateway policies` | Запрос после применения политик шлюза. |
| `routeSelection` | &mdash; | Выбранный маршрут и проверенные маршруты. |
| `requestSnapshot` | `route policies` | Запрос после применения политик маршрута. |
| `requestSnapshot` | `final request` | Запрос в виде, отправляемом бэкенду, включая выбранный бэкенд. |
| `backendCallStart` | &mdash; | Прокси начал вызов вышестоящего сервиса. |
| `bodySnapshot` | `final request` | Тело запроса, отправленное бэкенду, в кодировке Base64. Событие появляется при наличии тела. |
| `backendCallResult` | &mdash; | Вышестоящий сервис вернул статус. Поле `error` содержит транспортную ошибку, если она возникла. |
| `responseSnapshot` | `raw response` | Ответ в точности в том виде, в котором его вернул бэкенд. Включает блок `proxy` с длительностями `requestProcessingDuration` и `upstreamDuration`. |
| `responseSnapshot` | `backend response ready` | Ответ бэкенда до обработки. |
| `responseSnapshot` | `final response` | Ответ в виде, возвращаемом клиенту. |
| `bodySnapshot` | `response` | Тело ответа в кодировке Base64. Событие появляется при наличии тела. |
| `requestFinished` | &mdash; | Прокси завершил запрос. |

## Трассировка запроса, отправленного agctl (режим inject) {#trace-a-request-that-agctl-sends-inject-mode}

Запустите `agctl proxy trace` с `--port` и URL запроса после `--`. `agctl` сам включает трассировку и отправляет запрос, поэтому отдельный клиент не нужен.

```sh
agctl proxy trace --local --raw --port 3000 -- http://example.com/headers
```

Хост из URL (`example.com`) задаёт заголовок `Host` запроса, но не используется для разрешения DNS. `agctl` всегда отправляет запрос на `127.0.0.1:<port>`.

После URL можно передать дополнительные аргументы `curl`, например заголовки или тело запроса.

```sh
agctl proxy trace --local --raw --port 3000 -- http://example.com/post \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"key":"value"}'
```

## Интерактивный терминальный интерфейс {#open-the-interactive-tui}

Не указывайте `--raw`, чтобы открыть трассировку в интерактивном текстовом терминальном интерфейсе (TUI). В нём можно переходить между событиями и подробно изучать состояние запроса и ответа.

```sh
agctl proxy trace --local --port 3000 -- http://example.com/headers
```

Пример TUI:
```console
╔═════════════════════Events gateway/agentgateway-proxy═════════════════════╗┌──────────────────── Raw Event ───────────────────┐
║#  Type           Summary                                                  ║│eventEnd: 1112                                    │
║1  Request Start  request started                                          ║│eventStart: null                                  │
║2  Snapshot       initial request                                          ║│message:                                          │
║3  Snapshot       gateway policies                                         ║│  type: requestFinished                           │
║4  Route          selected "httpbin/httpbin.00.http" (2 evaluated)         ║│severity: info                                    │
║5  Policies       effective policies: apiKey, authorization, basicAuth, co…║│                                                  │
║6  Snapshot       route policies                                           ║│                                                  │
║7  Snapshot       final request                                            ║│                                                  │
║8  Backend Start  10.244.0.7:8080                                          ║│                                                  │
║9  Backend Result status=200                                               ║│                                                  │
║10 Snapshot       backend response ready                                   ║│                                                  │
║11 Snapshot       final response                                           ║│                                                  │
║12 Request Done   request finished                                         ║│                                                  │
║                                                                           ║│                                                  │
║                                                                           ║│                                                  │
║                                                                           ║│                                                  │
║                                                                           ║│                                                  │
║                                                                           ║│                                                  │
╚═══════════════════════════════════════════════════════════════════════════╝└──────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────Help──────────────────────────────────────────────────────────────┐
│stream complete, press q to exit                                                                                               │
│tab: switch pane (events)   arrows: scroll selected pane   e/s/d: detail mode   q: quit                                        │
└───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

Нажмите **q** для выхода из TUI.
