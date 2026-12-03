---
title: Маршруты
weight: 30
description: "Сопоставляйте HTTP- и TCP-трафик на шлюзе и передавайте его бэкендам."
next: /configuration/traffic-management
---

{{< gloss "Route" >}}Маршруты{{< /gloss >}} — точки входа трафика в agentgateway. Они подключаются к [шлюзам]({{< link-hextra path="/documentation/configuration/gateways/" >}}) и направляют трафик к {{< gloss "Backend" >}}бэкендам{{< /gloss >}}.

## Типы маршрутов {#types-of-routes}

Можно настроить два типа маршрутов: HTTP (`routes`) и TCP (`tcpRoutes`).

### HTTP-маршруты {#http-routes}

[Шлюзы HTTP и HTTPS](../listeners/) используют `routes` для настройки HTTP-маршрутов. Эти маршруты поддерживают все возможности HTTP: {{< gloss "Matching" >}}сопоставление{{< /gloss >}} по пути, заголовкам, методу и параметрам запроса, а также фильтры и {{< gloss "Policy" >}}политики{{< /gloss >}} HTTP.

{{< tabs >}}
{{% tab name="UI" %}}
Чтобы добавить HTTP-маршрут в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают тот же маршрут `http-backend`, что и пример на вкладке **Файл конфигурации**.

1. Если шлюза `http-proxy` ещё нет, добавьте его. Шлюз должен существовать, чтобы его можно было выбрать в маршруте. Откройте **Traffic** > **Gateways**, нажмите **Add gateway**, задайте `http-proxy` в **Name** и `8080` в **Port**, оставьте **HTTP** в **Protocol** и нажмите **Save gateway**.
2. Откройте **Traffic** > **Routes** и нажмите **Add route**.
3. Выберите `http-proxy` в **Gateway**.
4. Введите `http-backend` в **Name** и `example.com` в **Hostnames**.
5. Выберите **Prefix** в **Path match** и введите `/` в **Path**.

   {{< reuse-image src="img/ui-add-route.png" srcDark="img/ui-add-route-dark.png" alt="Панель добавления маршрута http-backend на шлюзе http-proxy с полями условий сопоставления" >}}

6. В разделе **Backends** нажмите **Add backend** и введите `http.example.com:8080` в **Host**. Оставьте **Weight** равным `1`.

   {{< reuse-image src="img/ui-add-route-backend.png" srcDark="img/ui-add-route-backend-dark.png" alt="Панель добавления маршрута, прокрученная до бэкенда http.example.com:8080" >}}

7. Нажмите **Save route**.

Веб-интерфейс не записывает значения по умолчанию `protocol: HTTP` на шлюзе и `weight: 1` на бэкенде. Поле `gateways` он записывает одним значением вместо списка.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. в разделе [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Следующая конфигурация создаёт маршрут `http-backend`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  http-proxy:
    port: 8080
    protocol: HTTP
routes:
- name: http-backend
  gateways: [http-proxy]
  hostnames:
  - "example.com"
  matches:
  - path:
      pathPrefix: /
  backends:
  - host: http.example.com:8080
    weight: 1
```
{{% /tab %}}
{{< /tabs >}}

HTTP-маршруты поддерживают различные условия сопоставления входящих запросов. Подробнее см. в руководстве [Сопоставление запросов]({{< link-hextra path="/documentation/configuration/traffic-management/matching/" >}}).

### TCP-маршруты {#tcp-routes}

[Шлюзы TCP](../listeners) используют `tcpRoutes` вместо `routes`. Структура TCP-маршрутов проще, чем HTTP-маршрутов.

TCP-маршруты не поддерживают возможности HTTP: сопоставление по пути, заголовкам, методу и параметрам запроса, а также фильтры и политики HTTP.

{{< tabs >}}
{{% tab name="UI" %}}
Чтобы добавить TCP-маршрут в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают тот же маршрут `postgres-backend`, что и пример на вкладке **Файл конфигурации**.

1. Если TCP-шлюза ещё нет, добавьте его. Откройте **Traffic** > **Gateways**, нажмите **Add gateway**, введите `postgres-proxy` в **Name** и `5432` в **Port**, выберите **TCP** в **Protocol** и нажмите **Save gateway**.
2. Откройте **Traffic** > **Routes** и нажмите **Add route**.
3. Выберите **TCP** в **Kind**. Поля пути, метода, заголовков и параметров запроса исчезнут.
4. Выберите `postgres-proxy` в **Gateway** и введите `postgres-backend` в **Name**.
5. В разделе **Backends** нажмите **Add backend** и введите `postgres.example.com:5432` в **Host**. Оставьте **Weight** равным `1`.

   {{< reuse-image src="img/ui-routes-tcp.png" srcDark="img/ui-routes-tcp-dark.png" alt="Панель добавления маршрута с типом TCP, шлюзом postgres-proxy, именем postgres-backend и бэкендом postgres.example.com:5432 с весом 1" >}}

6. Нажмите **Save route**.

Веб-интерфейс не записывает значение по умолчанию `weight: 1` и задаёт `gateways` одним значением вместо списка.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Пример конфигурации:

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  postgres-proxy:
    port: 5432
    protocol: TCP
tcpRoutes:
- name: postgres-backend
  gateways: [postgres-proxy]
  backends:
  - host: postgres.example.com:5432
    weight: 1
```
{{% /tab %}}
{{< /tabs >}}

Подробнее см. в разделе [Сопоставление TCP-маршрутов]({{< link-hextra path="/documentation/configuration/traffic-management/matching#tcp-routes" >}}).

## Настройка маршрута {#route-configuration}

Маршруты задаются в разделах верхнего уровня `routes` и `tcpRoutes`. Для настройки доступны следующие поля:

| Поле | Описание |
|-------|-------------|
| `gateways` | Шлюзы, к которым подключается маршрут, в формате `<gateway-name>` или `<gateway-name>/<listener-name>`. Если не задано, маршрут подключается к шлюзу `default`. |
| `name` | Необязательное имя маршрута. |
| `hostnames` | Список имён хостов, трафик которых обслуживает маршрут. Маршрут HTTP сопоставляет заголовок запроса `Host` без учёта регистра и передаёт его в исходном регистре. |
| `matches` | Определяет правила сопоставления маршрута: путь, заголовки, методы и параметры запроса. Другие возможности см. в руководстве [Сопоставление запросов]({{< link-hextra path="/documentation/configuration/traffic-management/matching/" >}}). |
| `backends` | Задаёт сервисы {{< gloss "Backend" >}}бэкендов{{< /gloss >}}, которым передаётся трафик. |
| `policies` | Необязательные {{< gloss "Policy" >}}политики{{< /gloss >}} маршрута. |

### Настройка бэкенда {#backend-configuration}

Маршруты передают трафик бэкендам, для настройки которых доступны следующие поля:

| Поле | Описание |
|-------|-------------|
| `host` | Имя хоста или IP-адрес бэкенда. |
| `weight` | Вес для распределения нагрузки между бэкендами. |

Более сложные настройки бэкендов, например MCP-серверов и провайдеров LLM, см. в разделе [Бэкенды]({{< link-hextra path="/documentation/configuration/backends" >}}).

### Пример конфигурации с политиками {#example-configuration-with-policies}

Следующий пример показывает маршрут с политикой CORS:

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    cors:
      allowOrigins:
      - "*"
      allowHeaders:
      - mcp-protocol-version
      - content-type
      - cache-control
      exposeHeaders:
      - "Mcp-Session-Id"
  backends:
  - mcp:
      targets:
      - name: everything
        stdio:
          cmd: npx
          args: ["@modelcontextprotocol/server-everything"]
```

## Дальнейшие действия {#next-steps}

После настройки маршрутов примените к ним политики или изучите другие возможности управления трафиком.

{{< cards >}}
  {{< card path="/documentation/configuration/traffic-management/matching/" title="Сопоставление запросов" >}}
  {{< card path="/documentation/configuration/traffic-management/" title="Управление трафиком" >}}
  {{< card path="/documentation/configuration/resiliency/" title="Отказоустойчивость" >}}
  {{< card path="/documentation/configuration/security/" title="Безопасность" >}}
  {{< card path="/documentation/operations/config-resources/" title="Управление маршрутами с agctl" >}}
{{< /cards >}}
