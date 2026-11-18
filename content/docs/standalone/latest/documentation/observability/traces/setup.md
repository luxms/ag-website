---
title: Настройка трассировок
weight: 10
description: "Включите экспорт OTLP, настройте аутентификацию и TLS, частоту выборки, фильтрацию спанов и их атрибуты в agentgateway."
---

Agentgateway нативно экспортирует распределённые трассировки по OTLP (OpenTelemetry Protocol). Трассировки включают спаны HTTP, MCP и LLM с атрибутами, соответствующими [семантическим соглашениям OpenTelemetry для генеративного ИИ](https://opentelemetry.io/docs/specs/semconv/gen-ai/).

## Включение трассировки {#enable-tracing}

Чтобы включить трассировку в agentgateway, добавьте блок `tracing` в раздел `frontendPolicies` и укажите бэкенд, совместимый с OTLP. Примеры настройки бэкендов трассировки см. в разделе [Примеры конфигураций трассировки]({{< link-hextra path="/documentation/observability/traces/configs/" >}}).

Трассировку можно включить в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).

1. Откройте страницу **Settings** > **Observability**, например [http://localhost:15000/ui/settings/observability](http://localhost:15000/ui/settings/observability).
2. Нажмите карточку **Tracing**.
3. На панели **Tracing** настройте следующие поля.
   1. **Host**: введите имя хоста и порт приёмника OTLP, например `localhost:4317`.
   2. **Protocol**: оставьте **gRPC**. Веб-интерфейс не записывает значение по умолчанию `protocol: grpc` в конфигурацию.
   3. **Random sampling**: введите `true`.

   {{< reuse-image src="img/ui-tracing-enable.png" srcDark="img/ui-tracing-enable-dark.png" alt="Панель Tracing: протокол gRPC в разделе Export и random sampling со значением true в разделе Sampling" >}}

4. Нажмите **Save policy**. На карточке **Tracing** появится **enabled**.

Веб-интерфейс сохраняет политику в `frontendPolicies.tracing` вашей конфигурации.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: localhost:4317
    randomSampling: true
```
{{% /tab %}}
{{< /tabs >}}

| Поле | Описание |
|-------|-------------|
| `host` | Имя хоста и порт приёмника OTLP. Значение зависит от способа установки agentgateway. Подробнее см. [Примеры конфигураций бэкендов трассировки]({{< link-hextra path="/documentation/observability/traces/configs/" >}}). |
| `randomSampling` | `true` для выборки каждого запроса или десятичное число от `0` до `1` для доли запросов (например, `0.1` для 10%). По умолчанию — `false` (новые трассировки не начинаются). Подробнее см. [Управление частотой выборки](#sampling). |

## Настройка аутентификации и TLS {#set-up-authentication-and-tls}

При подключении к бэкенду OTLP, требующему аутентификации, например SaaS-платформе наблюдаемости, используйте раздел `policies.requestHeaderModifier` для добавления обязательных заголовков аутентификации и `policies.backendTLS` для включения TLS. Эти параметры можно задать в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).

1. Откройте страницу **Settings** > **Observability**, например [http://localhost:15000/ui/settings/observability](http://localhost:15000/ui/settings/observability), и нажмите карточку **Tracing**.
2. На панели **Tracing** настройте следующие поля.
   1. **Host**: введите имя хоста и порт бэкенда OTLP, например `<your-otlp-endpoint>.com:443`.
   2. **Backend policies**: введите следующий YAML для включения TLS и задания заголовка аутентификации.
      ```yaml
      backendTLS: {}
      requestHeaderModifier:
        set:
          Authorization: "Basic <api-key>"
      ```
   3. **Protocol**: выберите **HTTP**. Если бэкенд использует путь, отличный от пути по умолчанию, введите его в поле **Path**.
   4. **Random sampling**: введите `true`.
3. Нажмите **Save policy**.

Полный пример см. в [интеграции Langfuse]({{< link-hextra path="/integrations/llm/observability/langfuse/" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: <your-otlp-endpoint>.com:443
    protocol: http
    randomSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          Authorization: "Basic <api-key>"
```
{{% /tab %}}
{{< /tabs >}}

| Поле | Описание |
|-------|-------------|
| `policies.requestHeaderModifier.set` | Заголовки, задаваемые в каждом запросе экспорта OTLP. Используйте их для передачи ключей API или токенов аутентификации бэкенду. |
| `policies.backendTLS` | Параметры TLS для соединения с бэкендом. Задайте `{}` для использования TLS с системными центрами сертификации (обязательно для публичных конечных точек HTTPS). |

## Управление частотой выборки {#sampling}

Параметр `randomSampling` управляет долей запросов, для которых экспортируются спаны. Задайте `randomSampling: true` для выборки 100% запросов или десятичное число от `0` до `1` для доли запросов.

Три параметра выборки определяют, будет ли запрос трассироваться. Применяемый параметр зависит от входящего запроса.

| Параметр | Когда применяется | По умолчанию |
|---------|--------------|---------|
| `randomSampling` | Входящий запрос ещё не содержит трассировку, поэтому agentgateway должен решить, начинать ли её. | `false` |
| `clientSampling` | Входящий запрос содержит `traceparent` с признаком включения в выборку (флаг выборки — `01`). | `true` |
| `parentNotSampled` | Входящий запрос содержит `traceparent` без включения в выборку (флаг выборки — `00`). | `false` |

К каждому запросу применяется только один параметр. Поскольку значение `clientSampling` по умолчанию — `true`, agentgateway продолжает клиентские трассировки, включённые в выборку, даже при `randomSampling`, равном `false`. По умолчанию отсутствие выборки у родителя учитывается. Задайте `parentNotSampled: true`, чтобы всё же трассировать такие запросы и передавать флаг выборки (`01`) вышестоящему сервису. Каждый параметр принимает `true`, `false` или долю выборки от `0` до `1`.

В следующем примере нужно включить в выборку 10% запросов.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте страницу **Settings** > **Observability** и нажмите карточку **Tracing**.
2. В разделе **Sampling** введите `0.1` в поле **Random sampling**.
3. Необязательно: введите значение для **Client sampling** или **Parent not sampled**. Каждое поле принимает `true`, `false` или долю выборки.
4. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: localhost:4317
    randomSampling: 0.1   # sample 10% of requests
```
{{% /tab %}}
{{< /tabs >}}

## Фильтрация спанов {#filter-spans}

В поле `filter` задайте выражение [CEL]({{< link-hextra path="/reference/cel/" >}}), определяющее, какие спаны из выборки экспортируются. Спан экспортируется только тогда, когда выражение возвращает `true`. Фильтр выполняется после выборки, поэтому обрабатывает спаны, выбранные любым из трёх параметров выборки.

Следующий пример экспортирует только спаны запросов с кодом HTTP-ответа 400 или выше.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте страницу **Settings** > **Observability** и нажмите карточку **Tracing**.
2. В разделе **Sampling** введите `response.code >= 400` в поле **Filter**.

   {{< reuse-image src="img/ui-tracing-filter.png" srcDark="img/ui-tracing-filter-dark.png" alt="Панель Tracing с random sampling, равным true, и фильтром response.code >= 400" >}}

3. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: localhost:4317
    randomSampling: true
    filter: 'response.code >= 400'
```
{{% /tab %}}
{{< /tabs >}}

Можно комбинировать условия, чтобы экспортировать определённый трафик. Ниже приведены типичные шаблоны фильтрации:

| Цель | Выражение CEL |
|------|----------------|
| Экспортировать только ошибки | `response.code >= 400` |
| Экспортировать только запросы LLM | `gen_ai.provider != ""` |
| Экспортировать по пользователю | `request.headers["x-user-id"] == "user-123"` |
| Экспортировать ошибки или медленные запросы | `response.code >= 400 \|\| duration > 5000` |

Полный список доступных переменных CEL см. в [справочнике переменных CEL]({{< link-hextra path="/reference/cel/variables/" >}}).


## Настройка атрибутов спанов {#customize-span-attributes}

Agentgateway выдаёт стандартные атрибуты OpenTelemetry, перечисленные в разделе [Атрибуты спанов по умолчанию]({{< link-hextra path="/documentation/observability/traces/attribute-reference/" >}}). Вы можете [добавлять пользовательские атрибуты](#add-attributes) в спаны или [удалять атрибуты по умолчанию](#remove-attributes). Обратите внимание: настройка атрибутов спанов не применяется к дочерним спанам вызовов политик. Подробнее см. [Дочерние спаны вызовов политик]({{< link-hextra path="/documentation/observability/traces/attribute-reference/#policy-child-spans" >}}).

### Добавление атрибутов спанов и ресурсов {#add-attributes}

Поле `attributes` добавляет пользовательские теги в отдельные спаны. Значения атрибутов вычисляются как выражения CEL для каждого запроса, поэтому могут быть динамическими. Например, выражение CEL может добавлять идентификатор пользователя из заголовка запроса или код HTTP-ответа.

Поле `resources` описывает сам процесс agentgateway. Значения ресурсов статичны и добавляются в каждый спан. Например, можно добавить имя процесса agentgateway, среду его выполнения и версию. Бэкенд трассировки использует атрибуты ресурсов для обозначения и группировки спанов в списке сервисов. Самый распространённый атрибут ресурса — `service.name`: он задаёт имя, отображаемое в бэкенде трассировки. Если не задан, по умолчанию используется `agentgateway`.

Следующий пример задаёт собственное имя сервиса и среду развёртывания в `resources`, а с помощью `attributes` добавляет идентификатор пользователя и путь запроса в каждый отдельный спан.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте страницу **Settings** > **Observability** и нажмите карточку **Tracing**.
2. В разделе **Attributes** добавьте атрибуты ресурсов.
   1. В разделе **Resource attributes** нажмите **service.name**, введите `"my-agentgateway"` в качестве значения и нажмите **Add**. Сохраните двойные кавычки: значение является строкой CEL.
   2. Нажмите **deployment.environment**, введите `"production"` в качестве значения и нажмите **Add**.
3. В разделе **Span attributes** добавьте атрибуты спанов.
   1. Введите `user.id` как имя и `request.headers["x-user-id"]` как значение, затем нажмите **Add**.
   2. Введите `request.path` как имя и `request.path` как значение, затем нажмите **Add**.

   {{< reuse-image src="img/ui-tracing-attributes.png" srcDark="img/ui-tracing-attributes-dark.png" alt="Раздел Attributes панели Tracing с атрибутами спанов user.id и request.path и атрибутами ресурсов service.name и deployment.environment" >}}

4. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: localhost:4317
    randomSampling: true
    resources:
      service.name: '"my-agentgateway"'
      deployment.environment: '"production"'
    attributes:
      user.id: 'request.headers["x-user-id"]'
      request.path: 'request.path'
```
{{% /tab %}}
{{< /tabs >}}

### Удаление атрибутов спанов {#remove-attributes}

Поле `remove` удаляет атрибуты из спанов перед применением выражений `attributes`. Это удобно для удаления атрибутов по умолчанию, которые избыточны или не должны экспортироваться.

Следующий пример удаляет из спана версию протокола HTTP и адрес клиента. Список `remove` сопоставляется с именами атрибутов спана запроса, перечисленными в разделе [Атрибуты спанов по умолчанию]({{< link-hextra path="/documentation/observability/traces/attribute-reference/" >}}). Имя, отсутствующее в спане, например использовавшиеся ранее `src.addr` или `http.version`, ничего не удаляет.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте страницу **Settings** > **Observability** и нажмите карточку **Tracing**.
2. В разделе **Attributes** добавьте каждый атрибут в **Remove attributes**.
   1. Введите `client.address` и нажмите **Add**.
   2. Введите `network.protocol.version` и нажмите **Add**.

   {{< reuse-image src="img/ui-tracing-remove.png" srcDark="img/ui-tracing-remove-dark.png" alt="Раздел Attributes панели Tracing с client.address и network.protocol.version в списке удаляемых атрибутов" >}}

3. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: localhost:4317
    randomSampling: true
    remove:
      - client.address
      - network.protocol.version
```
{{% /tab %}}
{{< /tabs >}}
