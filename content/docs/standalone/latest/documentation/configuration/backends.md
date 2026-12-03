---
title: Бэкенды
weight: 35
description: "Настройте бэкенды для маршрутизации трафика к хостам, провайдерам LLM и MCP-серверам."
prev: /configuration/listeners
---

{{< gloss "Backend" >}}Бэкенды{{< /gloss >}} agentgateway определяют, куда направляется трафик.
Agentgateway поддерживает разные бэкенды: обычные имена хостов и IP-адреса, {{< gloss "Provider" >}}провайдеров LLM{{< /gloss >}} и MCP-серверы.

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

## Статические хосты {#static-hosts}

Статические хосты можно добавить через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
В [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}) статические хосты входят в маршрут. Следующие действия создают тот же маршрут `api-v2`, что и вкладка **Файл конфигурации**. Он направляет 80% запросов в `api-v2.example.com:8080` и 20% в `api-v1.example.com:8080`.

1. Откройте **Traffic** > **Routes** и нажмите **Add route**. Для изменения существующего маршрута нажмите его значок **Edit route**.
2. Выберите `default` в **Gateway** и введите `api-v2` в **Name**. Веб-интерфейс требует имя маршрута.
3. В разделе **Backends** дважды нажмите **Add backend**.
4. Введите `api-v2.example.com:8080` в **Host** первого бэкенда и `80` в **Weight**.
5. Введите `api-v1.example.com:8080` в **Host** второго бэкенда и `20` в **Weight**.

   {{< reuse-image src="img/ui-route-weighted-backends.png" srcDark="img/ui-route-weighted-backends-dark.png" alt="Панель редактирования маршрута api-v2 с двумя бэкендами и весами 80 и 20" >}}

6. Нажмите **Save route**.

Для нового маршрута веб-интерфейс также записывает `gateways: default` и сопоставление префикса пути `/`. Это значения по умолчанию, поэтому маршрут работает так же, как на вкладке **Файл конфигурации**.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Простейший бэкенд — статическое имя хоста или IP-адрес. Статические хосты относятся к конфигурации на основе маршрутов и задаются в записи `routes`. Упрощённые режимы `llm` и `mcp` описывают только провайдеров LLM и цели MCP. Например:

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
    protocol: HTTP
routes:
- name: api-v2
  backends:
  - host: api-v2.example.com:8080
    weight: 80
  - host: api-v1.example.com:8080
    weight: 20
```
{{% /tab %}}
{{< /tabs >}}

## Срок жизни соединения с бэкендом {#connection-lifetime}

Используйте `policies.http.maxConnectionDuration`, чтобы прекратить повторное использование соединения после заданного срока. Agentgateway открывает новое соединение для последующих запросов и позволяет завершиться запросам старого соединения. Это настройка пула соединений, отдельная от тайм-аута запроса.

Проверки HTTP/2 PING выявляют не отвечающие соединения с вышестоящими сервисами, включая неактивные. Настройте интервал и тайм-аут подтверждения глобально в `config.backend`.

Проверки TCP keepalive по умолчанию включены для соединений с бэкендами. Чтобы настроить их для отдельного бэкенда, задайте `policies.tcp.keepalives`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  backend:
    h2KeepaliveInterval: 30s
    h2KeepaliveTimeout: 5s
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: api.example.com:8080
    policies:
      http:
        version: HTTP/2.0
        maxConnectionDuration: 10m
      tcp:
        keepalives:
          time: 60s
          interval: 30s
          retries: 5
```

| Поле | Описание |
| --- | --- |
| `config.backend.h2KeepaliveInterval` | Интервал между PING в соединениях HTTP/2 с вышестоящими сервисами, включая неактивные. По умолчанию `0s`, что отключает PING. Выберите разрешённый сервером интервал: некоторые gRPC-серверы отклоняют частые PING. |
| `config.backend.h2KeepaliveTimeout` | Время ожидания подтверждения PING перед закрытием не отвечающего соединения. По умолчанию `5s`; действует только при включённых PING. |
| `policies.http.version` | Задайте `HTTP/2.0`, чтобы использовать HTTP/2 для этого бэкенда, в том числе для запросов клиентов HTTP/1.1. При загрузке конфигурации другие варианты, например `HTTP/2` или `HTTP2`, отклоняются. Укажите поле для бэкенда gRPC. Без него запрос gRPC от клиента HTTP/1.1 передаётся по HTTP/1.1 и завершается со статусом gRPC `14` (`UNAVAILABLE`). Настройки PING не действуют для соединений HTTP/1. |
| `policies.http.maxConnectionDuration` | Максимальный возраст соединения для повторного использования новым запросом. Если не задано, срок не ограничен. Выполняющиеся запросы не прерываются. |
| `policies.tcp.keepalives.time` | Время простоя до первой проверки TCP keepalive. По умолчанию `3m`. |
| `policies.tcp.keepalives.interval` | Интервал между проверками TCP keepalive. По умолчанию `3m`. |
| `policies.tcp.keepalives.retries` | Число проверок без ответа до закрытия соединения. По умолчанию `9`. |
| `policies.tcp.keepalives.enabled` | Задайте `false`, чтобы отключить проверки TCP keepalive для этого бэкенда. По умолчанию `true`. |

Изменения `config.backend` требуют перезапуска процесса. Политики соединений отдельных бэкендов перечитываются вместе с остальной конфигурацией маршрутизации.

## Доступ к бэкенду через прямой прокси {#backend-tunnel}

Если бэкенд доступен только через прямой HTTP-прокси, например корпоративный прокси исходящего трафика, задайте для бэкенда политику `backendTunnel`. Agentgateway подключается к прокси, который разрешает имя хоста бэкенда. Agentgateway не переключается на прямое подключение. Пока прокси недоступен, запросы к бэкенду завершаются ответом `503`.

В следующем примере бэкенд HTTPS доступен через прямой прокси по адресу `127.0.0.1:3128`. Agentgateway запрашивает у прокси туннель CONNECT до `httpbin.org:443`, а затем устанавливает соединение TLS с бэкендом внутри туннеля.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: httpbin.org:443
    policies:
      backendTLS: {}
      backendTunnel:
        proxy:
          host: 127.0.0.1:3128
```

Для бэкенда с незашифрованным HTTP agentgateway по умолчанию отправляет прокси обычный запрос, например `GET http://httpbin.org/headers`. Затем прокси выполняет запрос сам. Чтобы и для такого бэкенда использовать туннель CONNECT, задайте `mode: connect`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: httpbin.org:80
    policies:
      backendTunnel:
        proxy:
          host: 127.0.0.1:3128
        mode: connect
```

| Поле | Описание |
| --- | --- |
| `backendTunnel.proxy.host` | Адрес прямого прокси в формате `host:port`. В отличие от `config.callouts.tunnel.url`, это поле не принимает URL. Значение вида `http://127.0.0.1:3128` отклоняется при загрузке конфигурации. |
| `backendTunnel.mode` | `auto` (по умолчанию) открывает туннель CONNECT для бэкенда с TLS и отправляет обычные прокси-запросы для незашифрованного HTTP. `connect` открывает туннель CONNECT для любого бэкенда. |
| `backendTunnel.policies.backendAuth` | Необязательные учётные данные прямого прокси. Agentgateway передаёт ключ в заголовке `Proxy-Authorization` как для запроса CONNECT, так и для обычных прокси-запросов. |

Чтобы проверить прохождение запросов через прямой прокси, просмотрите его журнал доступа. Например, Squid запишет `CONNECT httpbin.org:443` для первого примера и `CONNECT httpbin.org:80` для второго. Squid добавляет запись CONNECT только при закрытии туннеля.

## MCP-серверы {#mcp-servers}

MCP-бэкенд позволяет подключиться к MCP-серверу.
Ниже приведён простой пример доступа к локальному и удалённому MCP-серверам.
Подробнее см. в [руководстве по подключению MCP]({{< link-hextra path="/documentation/mcp/" >}}).

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  targets:
  - name: stdio-server
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
  - name: http-server
    mcp:
      host: https://example.com/mcp
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - mcp:
      targets:
      - name: stdio-server
        stdio:
          cmd: npx
          args: ["@modelcontextprotocol/server-everything"]
      - name: http-server
        mcp:
          host: https://example.com/mcp
```
{{< /tab >}}
{{< /tabs >}}

### Маршрутизация сеансов {#session-routing}

По умолчанию MCP-бэкенды используют маршрутизацию сеансов с состоянием: шлюз отслеживает идентификаторы сеансов и направляет последующие запросы тому же серверу. Для серверов без состояния сеанса на своей стороне задайте `statefulMode: stateless`. В этом режиме шлюз автоматически добавляет к каждому запросу последовательность инициализации, позволяя серверу обрабатывать запросы независимо.

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  statefulMode: stateless
  targets:
  - name: openapi-server
    openapi:
      host: petstore3.swagger.io:443
      schema:
        url: https://petstore3.swagger.io/api/v3/openapi.json
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - mcp:
      statefulMode: stateless
      targets:
      - name: openapi-server
        openapi:
          host: petstore3.swagger.io:443
          schema:
            url: https://petstore3.swagger.io/api/v3/openapi.json
```
{{< /tab >}}
{{< /tabs >}}

## Провайдеры LLM {#llm-providers}

Agentgateway напрямую поддерживает подключение к провайдерам LLM, например OpenAI и Anthropic.
Ниже приведён простой пример подключения к OpenAI.
Подробнее см. в [руководстве по использованию LLM]({{< link-hextra path="/documentation/llm/" >}}).

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: openai
    provider: openAI
    params:
      model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
      apiKey: "$OPENAI_API_KEY"
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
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
          model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
  policies:
    backendAuth:
      key: "$OPENAI_API_KEY"
```
{{< /tab >}}
{{< /tabs >}}

## AWS AgentCore

Бэкенд AWS направляет запросы в среду выполнения агентов [Amazon Bedrock AgentCore](https://aws.amazon.com/bedrock/agentcore/). Задайте бэкенд AWS внутри записи `routes`, как в следующем примере, или именованной записью верхнего уровня `backends`, на которую ссылаются несколько маршрутов.

Agentgateway определяет параметры подключения по `agentRuntimeArn`: запросы отправляются по TLS в конечную точку `bedrock-agentcore` региона AWS среды выполнения, по пути её вызова. Agentgateway подписывает каждый запрос AWS SigV4 с именем сервиса `bedrock-agentcore`, используя стандартный [поиск учётных данных AWS](https://docs.aws.amazon.com/sdkref/latest/guide/access.html) в среде. Для среды выполнения с авторизатором JWT задайте `policies.backendAuth.key`, заменяющую подпись SigV4. Инструкции для обоих режимов см. в разделе [Подключение к AWS Bedrock AgentCore]({{< link-hextra path="/documentation/agent/agentcore/" >}}).

Следующая конфигурация взята из [примера `traffic-aws-agentcore`](https://github.com/agentgateway/agentgateway/tree/v1.8.0/examples/traffic-aws-agentcore) в репозитории agentgateway.

{{% github-yaml url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.8.0/examples/traffic-aws-agentcore/config.yaml" %}}

| Параметр | Описание |
| -- | -- |
| `agentRuntimeArn` | ARN вызываемой среды выполнения агента AgentCore в формате `arn:aws:bedrock-agentcore:<region>:<account-id>:runtime/<runtime-id>`. |
| `qualifier` | Необязательная версия среды выполнения или квалификатор конечной точки для вызова, передаваемый параметром запроса `qualifier`. Если не задано, используется конечная точка `DEFAULT` среды выполнения. |
| `policies.requestHeaderModifier` | Необязательные заголовки перед отправкой запроса серверу, например `X-Amzn-Bedrock-AgentCore-Runtime-User-Id`, идентифицирующий пользователя в среде AgentCore. |

## Привязка сеанса {#session-affinity}

Если бэкенд разрешается в несколько конечных точек, agentgateway распределяет между ними нагрузку, и запросы одного клиента могут попадать в разные точки. Задайте политику бэкенда `sessionAffinity`, чтобы запросы с одинаковым значением направлялись одной конечной точке.

Выражение CEL `source` выбирает значение. Agentgateway хеширует его и сопоставляет конечной точке взвешенным rendezvous-хешированием. Каждая реплика выбирает одинаковую точку для одного значения без обмена состоянием с другими репликами.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8080
    policies:
      sessionAffinity:
        source: request.headers["x-session-id"]
```

| Поле | Обязательно | Описание |
| -- | -- | -- |
| `source` | Да | Выражение CEL, вычисляемое для запроса. Должно возвращать строку или байты. Запросы с одинаковым результатом направляются в одну работоспособную конечную точку. |

Типовые выражения `source` приведены ниже.

| Выражение | Привязка по |
| -- | -- |
| `request.headers["x-session-id"]` | Идентификатор сеанса, отправленный клиентом. |
| `string(source.address)` | IP-адрес клиента. |
| `jwt.sub` | Аутентифицированный пользователь, если на том же маршруте действует политика JWT. |

### Ограничения привязки сеанса {#what-session-affinity-does-not-do}

Привязка сеанса выполняется по возможности и **не гарантирует** постоянство сеанса. Agentgateway не сохраняет, в какую конечную точку направлялось значение. Для каждого запроса соответствие заново вычисляется по значению и набору работоспособных точек. Отсюда следуют два ограничения.

- **При изменении набора конечных точек меняется сопоставление.** Добавление, удаление или потеря точки перераспределяет часть значений, и клиент может перейти в другую точку посреди сеанса. Rendezvous-хеширование ограничивает изменения значениями, связанными с изменившейся точкой, но не исключает их.
- **Запрос без пригодного значения не привязывается.** Agentgateway использует обычную балансировку, если выражение не вычисляется, возвращает не строку и не байты либо пустое значение, например отсутствующий заголовок клиента. Сам по себе такой переход не приводит к отказу запроса.

Не используйте привязку сеанса для хранения серверного состояния, доступного только одной точке. Она подходит для повышения доли попаданий в кэш, предпочтительного сохранения разговора на одной реплике или упрощения отладки.

> [!TIP]
> Переход к обычной балансировке намеренно незаметен, поэтому ошибочное выражение внешне выглядит как работающая привязка. Каждый промах записывается на уровне `trace` с выражением и причиной. Если привязка не срабатывает, запустите agentgateway с журналированием trace. Подробнее см. [Трассировка запросов]({{< link-hextra path="/documentation/operations/trace-requests/" >}}).

Две функции выбирают конечную точку раньше привязки и имеют приоритет: маршрутизация инференса и сеанс MCP с состоянием, уже привязанный к серверу. На практике они не конфликтуют, поскольку относятся к разным бэкендам.

> [!NOTE]
> Эта политика не связана с разделом [Маршрутизация сеансов](#session-routing) MCP, определяющим, поддерживает ли agentgateway сеанс MCP с сервером. Привязка сеанса выбирает конечную точку; маршрутизация сеансов MCP задаёт управление сеансом протокола MCP.
