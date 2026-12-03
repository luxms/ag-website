---
title: Внешняя авторизация
weight: 40
description: "Передайте принятие решений об авторизации внешним сервисам, например OPA."
aliases:
  - ../external-authz/
---

Применяется к: {{< badge content="Слушатель" path="/documentation/configuration/listeners/">}} {{< badge content="Маршрут" path="/documentation/configuration/routes/">}} {{< badge content="Бэкенд" path="/documentation/configuration/backends/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

Если решения об {{< gloss "Authorization (AuthZ)" >}}авторизации{{< /gloss >}} принимаются вне процесса, используйте политику внешней авторизации.
Эта политика отправляет запрос из agentgateway внешнему серверу, например [Open Policy Agent](https://www.openpolicyagent.org/docs/envoy), который разрешает или запрещает запрос.
Настройте для этого [gRPC-сервис внешней авторизации](https://www.envoyproxy.io/docs/envoy/latest/api-v3/service/auth/v3/external_auth.proto) или HTTP-запросы.

## Внешняя авторизация gRPC {#grpc-external-authorization}

[gRPC-сервис внешней авторизации Envoy](https://www.envoyproxy.io/docs/envoy/latest/api-v3/service/auth/v3/external_auth.proto) предоставляет стандартный API для принятия решений об авторизации.
Agentgateway совместим с API gRPC-сервиса внешней авторизации Envoy.

> [!NOTE]
> gRPC обозначает протокол сервиса внешней авторизации. Он может авторизовывать пользовательские запросы как gRPC, так и HTTP.

Когда сервер ExtAuthz возвращает изменения заголовков, agentgateway использует `insert` вместо `append` для заголовков ответа. Это корректно задаёт заголовки, избегая возможного дублирования.

По умолчанию вызовы внешней авторизации gRPC имеют тайм-аут 2 секунды. Для другого значения задайте `policies.http.requestTimeout`.

Внешнюю авторизацию gRPC можно настроить через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют ту же политику `extAuthz`, что и пример **Упрощённая конфигурация (LLM)** на вкладке **Файл конфигурации**.

1. Создайте конфигурацию с моделью LLM без внешней авторизации. Политику вы добавите через веб-интерфейс.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   ```
2. Запустите agentgateway с этой конфигурацией.
3. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите плитку **External authz**.
4. В разделе **Target** замените **Host** по умолчанию на `localhost:9000`.
5. В **Authorization behavior** оставьте **gRPC** в **Protocol** и **Deny** в **Failure mode**.
6. Необязательно: в **gRPC details** добавьте метаданные для сервиса авторизации. В **Metadata** введите ключ `dev.agentgateway.jwt` и выражение CEL `{"claims": jwt}`, затем нажмите **Add**.

   {{< reuse-image src="img/ui-llm-policy-ext-authz-grpc.png" srcDark="img/ui-llm-policy-ext-authz-grpc-dark.png" alt="Панель внешней авторизации с параметрами gRPC и метаданными dev.agentgateway.jwt" >}}

7. Нажмите **Save policy**.

Политику внешней авторизации также можно добавить в **MCP** > **Policies** или в **Route policies** маршрута в **Traffic** > **Routes**.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    extAuthz:
      host: localhost:9000
      protocol:
        grpc:
          # Optional: metadata to send to the external authorization service
          # The value is a CEL expression
          metadata:
            dev.agentgateway.jwt: '{"claims": jwt}'
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    extAuthz:
      host: localhost:9000
      protocol:
        grpc:
          # Optional: metadata to send to the external authorization service
          # The value is a CEL expression
          metadata:
            dev.agentgateway.jwt: '{"claims": jwt}'
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    extAuthz:
      host: localhost:9000
      protocol:
        grpc:
          # Optional: metadata to send to the external authorization service
          # The value is a CEL expression
          metadata:
            dev.agentgateway.jwt: '{"claims": jwt}'
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

Остальные примеры раздела показывают только `extAuthz`. При необходимости применяйте их к слушателю, маршруту или бэкенду.

### Кэширование результатов авторизации {#cache-authorization-results}

Кэшируйте решения внешней авторизации gRPC через `extAuthz.cache`. Кэширование поддерживается только для `protocol.grpc`; HTTP-запросы всегда отправляются сервису авторизации.

> [!WARNING]
> Ключ кэша должен включать все свойства запроса, используемые сервисом для решения. Если сервис проверяет путь и `Authorization`, включите оба значения в `cache.key`. Иначе результат авторизации одного запроса может ошибочно использоваться для другого.

Если выражение `cache.key` не вычисляется или возвращает неподдерживаемое значение, agentgateway отправляет запрос сервису, но пропускает чтение и запись кэша для этого запроса.

Настройте кэш следующими полями:

| Поле | Описание |
|---|---|
| `cache.key` | Обязательный упорядоченный список из 1–16 выражений CEL для построения ключа кэша. |
| `cache.ttl` | Обязательный срок действия результата. Укажите длительность, например `"5m"`, выражение CEL, возвращающее длительность, или выражение CEL, возвращающее время истечения. Выражение вычисляется после применения ответа авторизации к запросу. |
| `cache.maxEntries` | Необязательное максимальное число результатов в кэше. По умолчанию `10000`. |

Пример конфигурации:

```yaml
extAuthz:
  host: localhost:9000
  protocol:
    grpc:
      metadata:
        dev.agentgateway.jwt: '{"claims": jwt}'
  cache:
    key:
      - request.method
      - request.path
      - request.headers["authorization"]
    ttl: '"5m"'
    maxEntries: 20000
```

## Внешняя авторизация HTTP {#http-external-authorization}

Внешняя авторизация HTTP отправляет обычные HTTP-запросы сервису авторизации.
Если сервис возвращает код 2xx, запрос разрешается. Иначе он отклоняется.

По умолчанию вызовы внешней авторизации HTTP имеют тайм-аут 2 секунды. Для другого значения задайте `policies.http.requestTimeout`.

Пример конфигурации: Полный набор параметров см. в [справочнике конфигурации]({{< link-hextra path="/reference/configuration" >}}).

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте панель политики **External authz**, например в **LLM** > **Policies**.
2. В разделе **Target** введите `localhost:9000` в **Host**.
3. В **Authorization behavior** выберите **HTTP** в **Protocol**.
4. В **Include request headers** введите `cookie` и нажмите **Add**. По умолчанию добавляется только `Authorization`.

   {{< reuse-image src="img/ui-llm-policy-ext-authz-http.png" srcDark="img/ui-llm-policy-ext-authz-http-dark.png" alt="Панель внешней авторизации с протоколом HTTP и заголовком запроса cookie" >}}

5. В **HTTP details** введите `"/auth" + request.path` в **Path expression**. Выражение отправляет запрос авторизации по пути `/auth/<original request path>`.
6. В **Include response headers** введите `x-auth-request-user` и нажмите **Add**. Этот необязательный шаг передаёт пользователя из ответа авторизации вышестоящему сервису.

   {{< reuse-image src="img/ui-llm-policy-ext-authz-http-details.png" srcDark="img/ui-llm-policy-ext-authz-http-details-dark.png" alt="Панель внешней авторизации с выражением HTTP-пути и заголовком ответа x-auth-request-user" >}}

7. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
extAuthz:
  host: localhost:9000
  includeRequestHeaders:
    # By default, only the Authorization header is included.
    - cookie
  protocol:
    http:
      # We send to /auth/<original request path>.
      path: |
        "/auth" + request.path
      includeResponseHeaders:
      # Pass the user request to the upstream service.
      # This is not required, and is just an example
      - x-auth-request-user
```
{{% /tab %}}
{{< /tabs >}}

Для сложных сценариев настройте параметры запроса к сервису авторизации и его ответа.
Например, `redirect` перенаправляет пользователя на страницу входа, а `metadata` извлекает сведения из ответа авторизации для журналов. Дополнительные параметры приведены в таблице.

|Параметр|Описание|
|---|---|
|`protocol.http.path`|Выражение CEL для построения пути запроса|
|`protocol.http.includeResponseHeaders`|Указанные заголовки ответа авторизации копируются в запрос к бэкенду.|
|`protocol.http.addRequestHeaders`|Заголовки для добавления в запрос авторизации на основе выражения CEL|
|`protocol.http.redirect`|При ответе сервера "unauthorized" перенаправляет на URL из выражения вместо прямого возврата ошибки.|
|`protocol.http.metadata`|Метаданные из ответа авторизации для переменной `extauthz`.|
|`includeRequestHeaders`|Заголовки для включения в запрос авторизации.<br>Если не задано, gRPC отправляет все заголовки, а HTTP — только 'Authorization'.|
|`includeRequestBody`|Параметры включения тела исходного запроса в запрос авторизации|
|`includeRequestBody.maxRequestBytes`|Максимальный размер буферизуемого тела запроса (по умолчанию 8192)|
|`includeRequestBody.allowPartialMessage`|При true отправляет часть тела, если оно превышает `maxRequestBytes`|

## Политики соединения с бэкендом {#backend-connection-policies}

Настройте политики соединения в `extAuthz` для защиты и настройки подключения agentgateway к сервису внешней авторизации: TLS, аутентификацию и тайм-ауты.

```yaml
extAuthz:
  host: authz-server:9001
  policies:
    backendTLS:
      root: /certs/ca.pem
      hostname: authz-server
    backendAuth:
      key:
        file: /secrets/api-key
    http:
      requestTimeout: "5s"
  protocol:
    grpc: {}
```

| Поле | Описание |
|-------|-------------|
| `policies.backendTLS` | Параметры TLS подключения к сервису авторизации. `root` задаёт сертификат центра сертификации, `hostname` переопределяет имя SNI, `insecure: true` отключает проверку сертификата (не рекомендуется для промышленной среды). |
| `policies.backendAuth` | Учётные данные для сервиса авторизации. Поддерживаются `key` (API-ключ из файла или напрямую), `gcp`, `aws` и `azure`. |
| `policies.http.requestTimeout` | Тайм-аут запроса в виде строки длительности, например `"5s"`. По умолчанию вызовы внешней авторизации gRPC и HTTP имеют тайм-аут 2 секунды. |
| `policies.tcp.connectTimeout` | Тайм-аут подключения в виде строки длительности, например `3s`. |

## Внешняя авторизация на уровне бэкенда {#backend-level-external-authorization}

Политику `extAuthz` также можно применить непосредственно к бэкенду. Она выполняется после выбора бэкенда и действует даже при балансировке или переключении маршрута между бэкендами. Используйте этот уровень, когда сервис авторизации меняет исходящий запрос, например добавляет токен, а не только разрешает входящий.

```yaml
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8080
    policies:
      extAuthz:
        host: localhost:9000
        protocol:
          grpc: {}
```

## Условное выполнение {#conditional-execution}

Для выбора сервера внешней авторизации по запросу используйте `conditional`. Например, направляйте административные пути на более строгий сервер, а остальные — на обычный. Подробнее см. [Условные политики]({{< link-hextra path="/documentation/configuration/policies/conditional-policies" >}}).

## Внешняя авторизация соединений {#network-extauthz}

Политика `extAuthz` вызывает сервис один раз на HTTP-запрос. Для одного вызова на клиентское соединение используйте политику входящих соединений `networkExtAuthz`.

Авторизация клиентского соединения полезна в следующих случаях.

- Шлюз передаёт TCP-трафик без HTTP-запросов для авторизации.
- Соединение длительное, а служебный вызов для каждого запроса слишком затратен относительно ценности решения.

Настройте авторизацию соединений в `frontendPolicies.networkExtAuthz`. Раздел принимает те же поля, что и `extAuthz`, с одним ограничением.

> [!IMPORTANT]
> Политика `networkExtAuthz` обращается к сервису только по HTTP, поэтому явно задайте `protocol.http`. По умолчанию `protocol` равен `grpc`: конфигурация без этого поля не запускается с ошибкой `frontendPolicies.networkExtAuthz only supports protocol.http`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  networkExtAuthz:
    host: localhost:9000
    protocol:
      http: {}

gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8080
```

Политика выполняется до обработки протокола, поэтому действует и на шлюз с трафиком без HTTP.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  networkExtAuthz:
    host: localhost:9000
    protocol:
      http: {}

gateways:
  default:
    port: 3000
    protocol: TCP
tcpRoutes:
- gateways: [default]
  backends:
  - host: localhost:8080
```

### Выбор авторизации запросов или соединений {#network-extauthz-compare}

Шлюз может использовать `extAuthz`, `networkExtAuthz` или обе политики. Определите, какой политике принадлежит решение. Таблица сравнивает описанную выше авторизацию запросов `extAuthz` с авторизацией соединений `networkExtAuthz`: место применения, доступные сервису данные и последствия отказа.

| | `extAuthz` | `networkExtAuthz` |
| -- | -- | -- |
| Выполнение | Один раз на HTTP-запрос | Один раз на клиентское соединение |
| Применение | Слушатель, маршрут или бэкенд | Шлюз или слушатель в `frontendPolicies` |
| Протокол шлюза | Только HTTP | Любой, включая `TCP` |
| Протокол вызова | `grpc` (по умолчанию) или `http` | Только `http` |
| Доступные данные | Метод, путь, заголовки и тело | Только атрибуты соединения: запрос ещё не прочитан |
| Последствия отказа | Отклоняется один запрос | Отклоняется всё соединение со всеми последующими запросами |

Обе политики можно задать одновременно. Используйте `networkExtAuthz` для общего разрешения или запрета соединения, а `extAuthz` — для отдельных запросов, требующих пути или заголовков.

Для решения по соединению на основе CEL без внешнего сервиса используйте [сетевую авторизацию]({{< link-hextra path="/documentation/configuration/security/authorization/network-authz/" >}}).
