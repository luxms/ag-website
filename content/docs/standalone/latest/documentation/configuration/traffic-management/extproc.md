---
title: Внешняя обработка (ExtProc)
weight: 16
description: "Изменяйте HTTP-запросы и ответы с помощью внешних gRPC-серверов."
---

Применяется к: {{< badge content="Прослушиватель" path="/documentation/configuration/listeners/">}} {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< gloss "ExtProc (External Processing)" >}}Внешняя обработка{{< /gloss >}} — расширенный фильтр, позволяющий произвольно изменять HTTP-запросы и ответы с помощью внешнего сервера обработки.

Agentgateway совместим на уровне API с [gRPC-службой External Processing](https://www.envoyproxy.io/docs/envoy/latest/api-v3/service/ext_proc/v3/external_processor.proto) Envoy.

## О внешней обработке {#about-external-processing}

Интеграция внешней обработки (ExtProc) agentgateway позволяет реализовать внешний gRPC-сервер обработки, который может читать и изменять любые части HTTP-запроса или ответа. Agentgateway извлекает из запроса или ответа определённые данные, например заголовки, тело или завершающие заголовки, и автоматически пересылает их серверу ExtProc. Сервер ExtProc изменяет эти атрибуты по вашим правилам и возвращает изменённые значения. Agentgateway подставляет изменённые атрибуты перед пересылкой трафика вышестоящему или нижестоящему сервису. Запрос или ответ также можно прервать в любой момент.

## Принцип работы {#how-it-works}

```mermaid
sequenceDiagram
    participant Client
    participant Agentgateway
    participant ExtProcServer
    participant Backend

    Client->>Agentgateway: Send request with headers
    Agentgateway->>ExtProcServer: Forward request headers
    ExtProcServer->>ExtProcServer: Modify headers
    ExtProcServer-->>Agentgateway: Send back modified headers 
    Agentgateway->>Agentgateway: Add headers to request
    Agentgateway->>Backend: Forward request to backend.
```

1. Клиент отправляет запрос с заголовками в agentgateway.
2. Agentgateway извлекает информацию о заголовках и отправляет её внешнему серверу обработки.
3. Внешний сервер обработки изменяет, добавляет или удаляет заголовки запроса.
4. Изменённые заголовки запроса отправляются обратно в agentgateway.
5. Изменённые заголовки добавляются в запрос.
6. Запрос пересылается сервису бэкенда.

## Режимы обработки сбоев {#failure-modes}

Параметр `extProc.failureMode` определяет, будет ли agentgateway пересылать запросы при недоступности внешнего сервера обработки. Выберите один из следующих режимов:

* **failOpen**: пересылать запросы сервису бэкенда, даже если соединение с внешним сервером обработки не удалось. Этот вариант можно выбрать, чтобы обеспечить доступность сервисов бэкенда при недоступности ExtProc.
* **failClosed (по умолчанию)**: блокирует запрос, если вызов сервера внешней обработки завершается ошибкой. Клиент получает ответ `500`. Запрос не доходит до бэкенда.

По умолчанию при открытии потока обработки agentgateway ожидает ответа внешнего сервера обработки 10 секунд. По истечении этого времени вызов считается неудачным, а дальнейшая судьба запроса определяется параметром `failureMode`. Чтобы задать другой тайм-аут, используйте `extProc.policies.http.requestTimeout`.

Для запросов с телом `failOpen` применяется только до отправки первых байтов тела внешнему серверу обработки. Если сервер недоступен или сбой происходит до этого момента, исходный запрос вместе с телом пересылается бэкенду. После начала потоковой передачи тела серверу сбой возвращает ошибку даже при `failOpen`. В режиме тела запроса по умолчанию `fullDuplexStreamed` передача тела начинается сразу после установления потока обработки, поэтому `failOpen` применяется только тогда, когда этот поток не удаётся установить.

Штатное закрытие соединения внешним сервером обработки отличается от сбоя. Если сервер завершает обработку запроса и закрывает свой gRPC-поток, шлюз пропускает все последующие этапы внешней обработки этого обмена. Запрос продолжает путь к бэкенду, а ответ вышестоящего сервиса возвращается клиенту даже при `extProc.failureMode`, равном `failClosed`.

Если клиент отключается, пока шлюз ждёт ответ внешнего обработчика, шлюз сбрасывает поток gRPC к серверу внешней обработки. Это происходит как на этапе запроса, так и на этапе ответа. Сброс позволяет серверу освободить ресурсы, поставленные в очередь для этого обмена, без ожидания обычного завершения ответа.

## Совместимость {#compatibility}

[gRPC-служба External Processing](https://www.envoyproxy.io/docs/envoy/latest/api-v3/service/ext_proc/v3/external_processor.proto) разработана для Envoy
и содержит ряд специфичных для Envoy полей, не имеющих смысла вне Envoy.
Хотя agentgateway стремится поддерживать API максимально полно, существуют некоторые пробелы.

Ниже приведён неполный список этих пробелов:
* Изменение заголовков и тела ответа поддерживается, но только на соответствующем этапе обработки ответа.
* `dynamic_metadata` принимаются из ответов на обработку заголовков запроса и ответа. `dynamic_metadata`, отправленные после обработки заголовков, игнорируются.
* `mode_override` применяется только при `processingOptions.allowModeOverride`, равном `true`, и только на соответствующем этапе заголовков запроса или ответа. Значения `mode_override` на этапе тела и переопределения, полученные после начала полнодуплексной потоковой передачи, игнорируются.
* `override_message_timeout` игнорируется во всех ответах.
* `clear_route_cache` игнорируется в ответах. У agentgateway нет кеша маршрутов.
* `status.CONTINUE_AND_REPLACE` игнорируется в ответах.

`ImmediateResponse` поддерживается на этапах заголовков запроса, тела запроса, заголовков ответа и тела ответа. Если внешний обработчик возвращает `ImmediateResponse`, agentgateway прекращает текущий обмен и возвращает этот ответ нижестоящему клиенту.

Если какая-либо несовместимость вызывает проблемы с вашим внешним сервером обработки, создайте issue в [репозитории agentgateway на GitHub](https://github.com/agentgateway/agentgateway/issues).

## Настройка {#setup}

Внешнюю обработку можно настроить для одного маршрута в `routes[].policies.extProc` либо для всех маршрутов шлюза в `gateways.<name>.extProc`. Если заданы обе политики, запрос проходит через оба сервера внешней обработки. Настройка `failureMode` действует только для сервера из того же блока `extProc`. Например, режим маршрута `failOpen` не пропустит запрос, если на уровне шлюза недоступен сервер с `failClosed`.

Следующий пример настраивает внешнюю обработку для одного маршрута.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - ai:
     name: openai
     provider:
       openAI:
         # Optional; overrides the model in requests
         model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
  policies:
    backendAuth:
      key: "$OPEN_AI_APIKEY"
    extProc:
      host: "extproc.com:9000"
      failureMode: failClosed
```

В следующем примере обрабатывается каждый запрос, полученный шлюзом `default`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
    extProc:
      host: localhost:9000
      failureMode: failClosed
routes:
- backends:
  - host: localhost:8080
```

## Настройка параметров обработки {#configure-processing-options}

По умолчанию ExtProc отправляет внешней службе обработки заголовки и завершающие заголовки запроса и ответа, а тела запроса и ответа передаёт потоком. Чтобы изменить набор этапов запроса или ответа, отправляемых обработчику, настройте `extProc.processingOptions`.

> [!NOTE]
> Режим тела по умолчанию — `fullDuplexStreamed`. Если внешний обработчик должен проверить полное тело до его пересылки agentgateway, используйте `buffered` или `bufferedPartial` и учитывайте ограничение буфера тела шлюза: по умолчанию 2 MiB или 32 MiB для запросов, поступающих в обработку LLM. Для изменения ограничения задайте `frontendPolicies.http.maxBufferSize`. О буферизации тел запросов и ответов вне ExtProc см. [Буферизация тела]({{< link-hextra path="/documentation/configuration/traffic-management/buffer/" >}}).

| Поле | По умолчанию | Значения | Описание |
| --- | --- | --- | --- |
| `extProc.processingOptions.requestHeaderMode` | `send` | `send`, `skip` | Отправлять или пропускать заголовки запроса. |
| `extProc.processingOptions.responseHeaderMode` | `send` | `send`, `skip` | Отправлять или пропускать заголовки ответа. |
| `extProc.processingOptions.requestBodyMode` | `fullDuplexStreamed` | `none`, `buffered`, `bufferedPartial`, `fullDuplexStreamed` | Управляет отправкой тел запросов. `none` пропускает тело. `buffered` буферизует тело целиком и возвращает ошибку, если оно превышает ограничение буфера тела шлюза, по умолчанию 2 MiB. `bufferedPartial` буферизует до этого ограничения и отправляет буферизованное начало, если тело больше. `fullDuplexStreamed` передаёт тело внешнему обработчику потоком. |
| `extProc.processingOptions.responseBodyMode` | `fullDuplexStreamed` | `none`, `buffered`, `bufferedPartial`, `fullDuplexStreamed` | Управляет отправкой тел ответов. Режимы тела ведут себя так же, как `requestBodyMode`, но применяются к ответам вышестоящего сервиса. |
| `extProc.processingOptions.requestTrailerMode` | `send` | `send`, `skip` | Отправлять или пропускать завершающие заголовки запроса. |
| `extProc.processingOptions.responseTrailerMode` | `send` | `send`, `skip` | Отправлять или пропускать завершающие заголовки ответа. |
| `extProc.processingOptions.allowModeOverride` | `false` | `true`, `false` | Разрешает значениям `mode_override`, возвращаемым внешним обработчиком в соответствующих ответах на обработку заголовков, изменять последующие этапы обработки запроса и ответа в том же обмене. |

Следующий пример отправляет заголовки и завершающие заголовки, буферизует тела запросов до ограничения буфера тела, пропускает тела ответов и разрешает внешнему обработчику переопределять последующие этапы обработки после соответствующего ответа на обработку заголовков.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - mcp:
      targets:
      - name: default
        sse:
          host: mcp.example.com
          port: 8080
          path: /sse
  policies:
    extProc:
      host: "extproc.com:9000"
      failureMode: failClosed
      processingOptions:
        requestHeaderMode: send
        responseHeaderMode: send
        requestBodyMode: bufferedPartial
        responseBodyMode: none
        requestTrailerMode: send
        responseTrailerMode: send
        allowModeOverride: true
```

Также можно задавать `processingOptions` внутри условной политики ExtProc. Каждая запись условной политики может использовать собственные настройки этапов.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - mcp:
      targets:
      - name: default
        sse:
          host: mcp.example.com
          port: 8080
          path: /sse
  policies:
    extProc:
      conditional:
      - condition: 'request.path.startsWith("/upload")'
        host: "extproc.com:9000"
        processingOptions:
          requestBodyMode: buffered
          responseBodyMode: none
      - host: "extproc.com:9000"
        processingOptions:
          requestBodyMode: none
          responseBodyMode: none
```

## Условное выполнение {#conditional-execution}

Чтобы направлять на внешнюю обработку только определённые запросы, используйте поле `conditional`. Например, можно пропускать LLM-трафик чата через фильтр содержимого, а все остальные запросы отправлять в обход обработчика. Подробнее см. [Условные политики]({{< link-hextra path="/documentation/configuration/policies/conditional-policies" >}}).

## Выбор назначения внешним обработчиком {#dynamic-target}

Динамический бэкенд соединяется с назначением, указанным в самом запросе: в заголовке `:authority` или URI. Это работает, когда клиент уже знает, куда должен идти запрос, но не тогда, когда решение принимает внешний обработчик, например плоскость управления, выбирающая рабочий под для каждого запроса.

Внешний обработчик уже может возвращать стандартные `dynamic_metadata` Envoy вместе со своим решением, а agentgateway предоставляет эти метаданные в CEL как `extproc.*`. Задайте выражение `target` для динамического бэкенда, чтобы соединяться с назначением непосредственно из этих метаданных, вместо того чтобы заставлять обработчик передавать его изменением authority запроса.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    extProc:
      host: "extproc.com:9000"
  backends:
  - dynamic:
      target: 'extproc.workerIp + ":" + string(extproc.workerPort)'
```

| Поле | Обязательно | Описание |
| -- | -- | -- |
| `dynamic.target` | Нет | Выражение CEL, вычисляющее назначение для соединения. Оно должно возвращать строку `host:port`. Если не задано, agentgateway соединяется с назначением из запроса, как динамический бэкенд в более ранних версиях. |

Agentgateway выбирает назначение в фиксированном порядке: переопределение внутри процесса, выражение `target`, затем назначение из запроса. Назначение из запроса используется только без `target`. Если `target` задано и выражение не удаётся вычислить, запрос отклоняется.

Доступные выражению переменные CEL зависят от типа маршрута.

| Тип маршрута | Доступно выражению | Резервное поведение без `target` |
| -- | -- | -- |
| Маршрут HTTP | Полный контекст запроса, включая метаданные `extproc.*`, возвращённые политикой `extProc`. | Заголовок `:authority` или URI запроса. |
| Маршрут TCP | `source.*` и `destination.*`, где `destination.hostname` — обнаруженное TLS SNI. | Обнаруженное имя хоста SNI и порт. Запрос TCP без SNI завершается ошибкой. |

Учитывайте следующие ограничения.

- **Выражение должно возвращать строку.** При другом типе запрос завершается ошибкой. Agentgateway пишет в журнал `dynamic backend target expression must evaluate to a host:port string`.
- **Если выражение не вычисляется, запрос отклоняется.** Agentgateway не переключается на назначение из запроса. В журнал записывается `dynamic backend target expression eval` и ошибка вычисления.
- **Назначение должно иметь вид `host:port`.** Путь к сокету Unix, например `unix:/run/admin.sock`, приводит к ошибке запроса. Agentgateway пишет в журнал `dynamic backend target "unix:/run/admin.sock" must be a host:port`.
- **Назначения loopback и link-local блокируются.** Цели, разрешаемые в адреса вроде `127.0.0.1` или `169.254.169.254`, приводят к ошибке `503`. О блокируемых адресах и переопределении `config.backend.allowDynamicLoopback` см. [Назначения loopback и link-local]({{< link-hextra path="/documentation/configuration/egress-proxy/#loopback-destinations" >}}).
- **`inferenceRouting` нельзя сочетать с динамическим бэкендом.** Запрос, к которому применяются оба, завершается ошибкой. Agentgateway пишет в журнал `inferenceRouting is not supported with dynamic backends`.

Записи об этих ошибках остаются в журнале. По умолчанию клиент получает ответ `503` с телом `internal error`.

> [!WARNING]
> Выражение выбирает адрес, к которому подключается agentgateway, поэтому источник его входных данных определяет направление трафика. Если выражение читает `extproc.*`, вы доверяете внешнему обработчику выбор назначения. Считайте этот обработчик частью границы доверия шлюза, используйте контролируемое вами соединение и не стройте цель из заголовков, переданных клиентом.

