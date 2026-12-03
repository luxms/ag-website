---
title: Шлюзы
weight: 20
description: "Задайте именованные шлюзы с портами и слушателями, через которые трафик LLM, MCP, веб-интерфейса и маршрутов поступает в agentgateway."
prev: /configuration/overview
next: /configuration/listeners
---

Шлюзы — точки входа в agentgateway. Каждый шлюз представляет именованный порт прослушивания. К нему подключаются обслуживающие трафик конечные точки: HTTP- и TCP-маршруты, модели LLM, цели MCP и веб-интерфейс agentgateway.

У каждого шлюза один или несколько слушателей. Для одного имени хоста достаточно неявного слушателя шлюза. При обслуживании нескольких имён на одном порту шлюз определяет отдельный именованный слушатель для каждого.

Подключение к шлюзу по имени позволяет обслуживать несколько конечных точек на одном порту или предоставлять одинаковые маршруты на нескольких портах.

> [!NOTE]
> Шлюзы заменяют поле `binds`. Оно продолжает работать, но устарело. Помощь с преобразованием существующей конфигурации см. в разделе [Миграция с binds](#migrate-from-binds).

## Связь шлюзов, слушателей и маршрутов {#concepts}

Конфигурация agentgateway состоит из трёх уровней.

* **Шлюзы** определяют место входа трафика: порт, а также необязательные протокол и параметры TLS. Они задаются отображением, поэтому у каждого есть имя для ссылок из других разделов.
* **Слушатели** при необходимости разделяют шлюз. Используйте их для нескольких имён хостов с разными сертификатами TLS на одном порту. Без явных слушателей шлюз имеет один неявный.
* **Маршруты** определяют сопоставление и передачу трафика, поступающего на шлюз. Они задаются на верхнем уровне и подключаются к шлюзам по имени, позволяя одному маршруту обслуживать несколько шлюзов.

Разделы `llm`, `mcp` и `ui` подключаются к шлюзам так же, как маршруты.

Следующая диаграмма показывает движение трафика слева направо через три уровня для двух шлюзов.

* Шлюз `default` на порту 3000 не задаёт `listeners` и получает один неявный слушатель для всех имён хостов. Его не требуется настраивать; пунктирная рамка обозначает неявность.
* Шлюз `web` на порту 8443 разделяет порт между двумя именованными слушателями для разных имён хостов.
* В последнем столбце маршруты, LLM, MCP и веб-интерфейс подключаются по имени. Маршрут с `web` обслуживают все слушатели шлюза: и `discrete`, и `wildcard`. Маршрут с `web/discrete` обслуживает только этот слушатель.

```mermaid
flowchart LR
    C(["Client<br/>traffic"]):::client

    subgraph gw["gateways: where traffic enters"]
        GD["default<br/>port 3000"]:::gateway
        GW["web<br/>port 8443"]:::gateway
    end

    subgraph ls["listeners: split one port by hostname"]
        LI["implicit listener<br/>all hostnames"]:::implicit
        LD["discrete<br/>a.example.com"]:::listener
        LW["wildcard<br/>*.example.com"]:::listener
    end

    subgraph at["routes and endpoints: attach by name"]
        RD["route<br/>gateways: [default]"]:::route
        FE["llm / mcp / ui<br/>gateways: [default]"]:::endpoint
        RA["route<br/>gateways: [web/discrete]"]:::route
        RW["route<br/>gateways: [web]"]:::route
    end

    C --> GD
    C --> GW
    GD --> LI
    GW --> LD
    GW --> LW
    LI --> RD
    LI --> FE
    LD --> RA
    LD --> RW
    LW --> RW

    %% Stroke-only styling, so node text follows the light or dark page theme.
    %% Border weight and dashes carry the meaning, not color alone.
    classDef client stroke:#7734be,stroke-width:1px,stroke-dasharray:4 3;
    classDef gateway stroke:#7734be,stroke-width:3px;
    classDef listener stroke:#7734be,stroke-width:2px,stroke-dasharray:6 3;
    classDef implicit stroke:#7734be,stroke-width:1px,stroke-dasharray:2 3;
    classDef route stroke:#7734be,stroke-width:1px;
    classDef endpoint stroke:#7734be,stroke-width:1px,stroke-dasharray:2 2;
```

## Создание шлюза {#define}

Шлюз можно создать через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}) создают тот же шлюз `default` и маршрут, что и пример на вкладке **Файл конфигурации**.

1. Откройте **Traffic** > **Gateways** и нажмите **Add gateway**.
2. Выберите **Default gateway**. Поле **Name** получит значение `default`. Веб-интерфейс принимает это имя только при выбранном параметре. Параметр недоступен, если другой шлюз уже используется по умолчанию.
3. Введите `3000` в **Port**.
4. Выберите **HTTP** в **Protocol**. Для предварительного просмотра изменения файла конфигурации нажмите **View diff**.

   {{< reuse-image src="img/ui-add-gateway.png" srcDark="img/ui-add-gateway-dark.png" alt="Панель добавления шлюза с выбранным Default gateway: имя default, порт 3000" >}}

5. Нажмите **Save gateway**.
6. Откройте **Traffic** > **Routes** и нажмите **Add route**.
7. Выберите `default` в **Gateway** и введите `local-backend` в **Name**. Веб-интерфейс требует имя маршрута.
8. В разделе **Backends** нажмите **Add backend** и введите `localhost:8000` в **Host**.
9. Нажмите **Save route**.

Веб-интерфейс записывает `gateways: default` и сопоставление префикса пути `/` на маршруте. Это значения по умолчанию, поэтому маршрут работает так же, как на вкладке **Файл конфигурации**.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Каждый ключ отображения `gateways` — имя шлюза. Каждому шлюзу нужен `port`. Следующая конфигурация принимает HTTP на порту 3000 и передаёт его бэкенду на `localhost:8000`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: local-backend
  backends:
  - host: localhost:8000
```

Маршрут примера не задаёт `gateways`. Без этого поля он подключается к шлюзу `default`. Это имя основного шлюза позволяет сократить простые конфигурации.
{{% /tab %}}
{{< /tabs >}}

### Выбор адреса прослушивания {#bind-address}

Задайте IPv4- или IPv6-адрес в `bindAddress`, чтобы ограничить сетевой интерфейс шлюза. Без этого поля он слушает все интерфейсы. Например, используйте обратную петлю, если вспомогательный контейнер должен принимать трафик только от процессов того же пода или сетевого пространства имён хоста.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    bindAddress: 127.0.0.1
    port: 3000
routes:
- backends:
  - host: localhost:8000
```

| Поле | Описание |
| --- | --- |
| `gateways.default.bindAddress` | Локальный IP-адрес прослушивания. Для обратной петли используйте `127.0.0.1` (IPv4) или `"::1"` (IPv6). Имена хостов недопустимы. Слушатель обратной петли не принимает подключения к IP пода или Service Kubernetes. При предоставлении шлюза через Service укажите доступный клиентам адрес. |
| `gateways.default.port` | Порт, общий для всех слушателей шлюза. |

Просмотр, создание, обновление и удаление шлюзов работающего экземпляра через командную строку описаны в разделе [Управление ресурсами конфигурации с agctl]({{< link-hextra path="/documentation/operations/config-resources/#agctl" >}}).

## Подключение маршрутов к шлюзу {#attach-routes}

Для подключения маршрута к конкретному шлюзу укажите его имя в `gateways` маршрута. Следующая конфигурация обслуживает два набора маршрутов на двух портах.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  public:
    port: 8080
  internal:
    port: 8081
routes:
- name: public-api
  gateways: [public]
  matches:
  - path:
      pathPrefix: /api
  backends:
  - host: api.example.com:443
- name: internal-admin
  gateways: [internal]
  matches:
  - path:
      pathPrefix: /admin
  backends:
  - host: admin.internal:8000
```

### Одни маршруты на нескольких шлюзах {#multiple-gateways}

Благодаря подключению по имени один маршрут может обслуживать несколько шлюзов. Типовой случай — предоставление одного API по открытому HTTP и HTTPS.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  http:
    port: 8080
  https:
    port: 8443
    tls:
      cert: ./certs/cert.pem
      key: ./certs/key.pem
routes:
- name: api
  gateways: [http, https]  # One route definition serves both ports
  backends:
  - host: api.example.com:443
```

## Добавление слушателей в шлюз {#listeners}

Используйте `listeners` для нескольких имён хостов с разными сертификатами TLS на одном порту. У каждого слушателя есть `name`, а маршруты ссылаются на него как `<gateway-name>/<listener-name>`.

При заданном `listeners` на самом шлюзе также можно задать `port` и `bindAddress`. Протокол, имя хоста и параметры TLS перенесите в каждый слушатель.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия создают те же шлюз и маршруты, что и пример на вкладке **Файл конфигурации**.

1. Откройте **Traffic** > **Gateways** и нажмите **Add gateway**.
2. Задайте **Name** и **Port**, например `web` и `8443`.
3. Выберите **Multiple listeners** и нажмите **Save gateway**. У шлюза появится один слушатель `listener1`.

   > [!NOTE]
   > Выберите **Multiple listeners** до изменения остальных полей. Этот вариант недоступен после выбора HTTPS или TLS либо добавления политики к шлюзу.

4. В таблице слушателей шлюза `web` нажмите **Edit listener** у `listener1` и заполните панель **Edit listener**.
   1. Введите `discrete` в **Name**.
   2. Выберите **HTTPS** в **Protocol**. Появится раздел **TLS**.
   3. Введите `a.example.com` в **Hostname**.
   4. Разверните **TLS**. Введите `./certs/cert-a.pem` в **Certificate** и `./certs/key-a.pem` в **Key**.

   {{< reuse-image src="img/ui-gateways-listener.png" srcDark="img/ui-gateways-listener-dark.png" alt="Панель редактирования listener1 на шлюзе web: слушатель HTTPS для a.example.com с сертификатом cert-a.pem и ключом key-a.pem" >}}

5. Нажмите **Save listener**.
6. В заголовке шлюза `web` нажмите значок **Add listener**. В панели **Add listener** создайте `wildcard` так же, как `discrete`.
   1. Введите `wildcard` в **Name**.
   2. Выберите **HTTPS** в **Protocol**.
   3. Введите `*.example.com` в **Hostname**.
   4. Разверните **TLS**. Введите `./certs/cert-wildcard.pem` в **Certificate** и `./certs/key-wildcard.pem` в **Key**.
   5. Нажмите **Save listener**.
7. Откройте **Traffic** > **Routes** и добавьте два маршрута. Для каждого нажмите **Add route**, задайте **Name**, выберите **Gateway**, добавьте **Host** бэкенда и нажмите **Save route**.
   * `a-only`: Выберите шлюз `web/discrete` и введите `a-backend.example.com:443`.
   * `everything-else`: Выберите **web (all HTTP listeners)** и введите `shared-backend.example.com:443`.

Файлы сертификата и ключа должны существовать при сохранении слушателя. Веб-интерфейс не записывает `protocol: HTTPS` в слушателях: он подразумевается при заданном `tls`.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  web:
    port: 8443
    listeners:
    - name: discrete
      hostname: a.example.com
      tls:
        cert: ./certs/cert-a.pem
        key: ./certs/key-a.pem
    - name: wildcard
      hostname: "*.example.com"
      tls:
        cert: ./certs/cert-wildcard.pem
        key: ./certs/key-wildcard.pem
routes:
- name: a-only
  gateways: [web/discrete]  # Serves a.example.com only
  backends:
  - host: a-backend.example.com:443
- name: everything-else
  gateways: [web]  # Serves every listener under the web gateway
  backends:
  - host: shared-backend.example.com:443
```
{{% /tab %}}
{{< /tabs >}}

Слушатели шлюза используют общий адрес и порт, поэтому не могут смешивать зашифрованный и открытый трафик. Если нужны HTTP и HTTPS, задайте два шлюза, как в разделе [Одни маршруты на нескольких шлюзах](#multiple-gateways).

## Протокол шлюза {#protocol}

Поле `protocol` определяет, принимает ли шлюз HTTP- или TCP-маршруты. Допустимы `HTTP`, `HTTPS`, `TCP` и `TLS`. Без поля используется `HTTP` или `HTTPS`, если задано `tls`.

Шлюзы TCP и TLS обслуживают `tcpRoutes` вместо `routes`.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Traffic** > **Gateways** и нажмите **Add gateway**.
2. Задайте **Name** и **Port**, например `tcp` и `9000`.
3. Выберите **TCP** в **Protocol** и нажмите **Save gateway**.

   {{< reuse-image src="img/ui-listeners-tcp.png" srcDark="img/ui-listeners-tcp-dark.png" alt="Панель добавления шлюза tcp на порту 9000 с протоколом TCP" >}}

4. Откройте **Traffic** > **Routes** и нажмите **Add route**.
5. Выберите **TCP** в **Kind** и `tcp` в **Gateway**.
6. Введите `tcp-backend` в **Name**. Веб-интерфейс требует имя маршрута.
7. Нажмите **Add backend** и введите `localhost:8000` в **Host**.
8. Нажмите **Save route**.

Веб-интерфейс записывает `gateways` одним значением `gateways: tcp` вместо списка. Обе формы подключают маршрут к шлюзу `tcp`.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  tcp:
    port: 9000
    protocol: TCP
tcpRoutes:
- name: tcp-backend
  gateways: [tcp]
  backends:
  - host: localhost:8000
```
{{% /tab %}}
{{< /tabs >}}

Подробнее о протоколах, включая завершение TLS и сквозную передачу, см. [Слушатели]({{< link-hextra path="/documentation/configuration/listeners/" >}}).

## Подключение LLM, MCP и веб-интерфейса к шлюзу {#features}

Разделы `llm`, `mcp` и `ui` принимают поле `gateways`, позволяя обслуживать их на одном порту. Каждый использует собственные пути: LLM — стандартные, например `/v1/chat/completions`, MCP — `/mcp`, а веб-интерфейс — остальные.

Следующая конфигурация предоставляет модель LLM, цель MCP и веб-интерфейс на порту 3000. Ни один раздел не задаёт `gateways`, поэтому все подключаются к шлюзу `default`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
mcp:
  targets:
  - name: everything
    stdio:
      cmd: npx
      args:
      - '@modelcontextprotocol/server-everything'
ui: {}
```

Без раздела `ui` веб-интерфейс доступен только на административном адресе `localhost:15000`, ограниченном обратной петлёй. Раздел `ui` открывает его на шлюзе для доступа с других хостов. Подробнее см. [Различие веб-интерфейса и административного интерфейса]({{< link-hextra path="/documentation/setup/ui/#admin-interface" >}}).

> [!WARNING]
> Веб-интерфейс на шлюзе доступен всем, кто может подключиться к порту. Перед открытием за пределами localhost защитите его аутентификацией, обычно [OIDC]({{< link-hextra path="/documentation/configuration/security/authentication/oidc/" >}}). Шлюз предоставляет только веб-интерфейс и его API. Отладочные конечные точки административного интерфейса, например `/config_dump`, на нём недоступны.

Каждый раздел подключается отдельно, поэтому их можно распределить по портам. Следующая конфигурация выделяет веб-интерфейсу собственный порт, сохраняя трафик LLM на общем шлюзе.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
  ui-gateway:
    port: 9000
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
ui:
  gateways: [ui-gateway]
```

## Применение политик к шлюзу {#policies}

Шлюзы и слушатели принимают те же политики, что и слушатели в `binds`: `jwtAuth`, `authorization`, `cors`, `basicAuth`, `apiKey`, `oidc`, `extAuthz`, `extProc` и `transformations`. Политика шлюза действует на весь входящий трафик, включая LLM, MCP и веб-интерфейс.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют политику CORS с вкладки **Файл конфигурации** в существующий шлюз `default`.

1. Откройте **Traffic** > **Gateways** и нажмите значок **Edit gateway** у шлюза `default`.
2. Нажмите **Gateway policies**, затем плитку **CORS**.
3. Заполните форму CORS.
   1. В **Allowed origins** введите `https://app.example.com` и нажмите **Add**.
   2. В **Allowed methods** оставьте выбранными **GET** и **POST**.
   3. В **Allowed headers** снимите **Allow all request headers**.

   {{< reuse-image src="img/ui-gateways-cors.png" srcDark="img/ui-gateways-cors-dark.png" alt="Форма CORS шлюза default с источником https://app.example.com, методами GET и POST и снятым Allow all request headers" >}}

4. Нажмите **Save** и закройте панель **Gateway policies**.
5. Нажмите **Save gateway**.

Для применения политики к отдельному слушателю нажмите его значок **Edit listener** и используйте раздел **Listener policies**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
    cors:  # Applies to every route on this gateway
      allowOrigins:
      - "https://app.example.com"
      allowMethods:
      - GET
      - POST
routes:
- backends:
  - host: localhost:8000
```
{{% /tab %}}
{{< /tabs >}}

Для более узкой области действия примените политику к слушателю или маршруту. Подробнее см. [Точки применения]({{< link-hextra path="/documentation/configuration/policies/attachment/" >}}).

## Миграция с binds {#migrate-from-binds}

Поле `binds` размещает слушатели и маршруты внутри каждого порта, поэтому маршрут принадлежит ровно одному слушателю. Шлюзы меняют эту связь: маршруты находятся на верхнем уровне и ссылаются на шлюзы по имени.

| Понятие | `binds` | `gateways` |
|---------|---------|------------|
| Порт | Запись списка `binds` | Именованная запись отображения `gateways` |
| Слушатель | `binds[].listeners[]` | `gateways.<name>.listeners[]` или сам шлюз |
| HTTP-маршруты | Вложены в `binds[].listeners[].routes` | Верхнеуровневые `routes`, подключённые через `gateways` |
| TCP-маршруты | Вложены в `binds[].listeners[].tcpRoutes` | Верхнеуровневые `tcpRoutes`, подключённые через `gateways` |
| Повторное использование на портах | Копия маршрута в каждом слушателе | Несколько шлюзов в одном маршруте |
| LLM, MCP и веб-интерфейс на одном порту с маршрутами | Не поддерживается | Каждый раздел подключается к одному шлюзу |

Следующая конфигурация использует `binds`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
binds:
- port: 3000
  listeners:
  - protocol: HTTP
    routes:
    - name: api
      matches:
      - path:
          pathPrefix: /api
      backends:
      - host: localhost:8000
```

Следующая конфигурация — эквивалент с `gateways`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
    protocol: HTTP
routes:
- name: api
  matches:
  - path:
      pathPrefix: /api
  backends:
  - host: localhost:8000
```

Преобразуйте конфигурацию через веб-интерфейс или редактирование файла.

{{< tabs >}}
{{% tab name="UI" %}}
1. Запустите agentgateway с конфигурацией `binds` и откройте **Traffic** > **Gateways**. Если есть `binds`, но нет `gateways`, появится баннер **Detected legacy binds config**.
2. Нажмите **Review migration**. Панель **Migrate binds to gateways** показывает текущую конфигурацию рядом с преобразованной.

   {{< reuse-image src="img/ui-gateways-migrate-binds.png" srcDark="img/ui-gateways-migrate-binds-dark.png" alt="Панель Migrate binds to gateways с конфигурацией binds рядом с преобразованной конфигурацией gateways" >}}

3. Проверьте различия и нажмите **Save**.

Для примера `binds` из этого раздела веб-интерфейс записывает такую же конфигурацию `gateways`, не указывая поле по умолчанию `protocol: HTTP`.

Следующие привязки веб-интерфейс оставляет в `binds`. Преобразуйте их вручную в файле конфигурации.
* Привязки с нестандартными `mode` или `tunnelProtocol`.
* Привязки со слушателями, смешивающими маршруты HTTP и TCP.
* Привязки со слушателями, смешивающими TLS и открытый трафик.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Для преобразования конфигурации:

1. Замените список `binds` отображением `gateways`. Назовите каждый порт. Основному шлюзу дайте имя `default`, чтобы маршруты и конечные точки подключались без явного поля `gateways`.
2. Перенесите `port` каждой привязки в шлюз. Если у неё один слушатель, также перенесите его `protocol`, `hostname` и `tls` в шлюз. При нескольких слушателях оставьте их в `listeners` шлюза и задайте каждому `name`.
3. Уберите обёртку `policies` у каждого слушателя. Шлюзы и слушатели принимают политики напрямую: `binds[].listeners[].policies.jwtAuth` становится `gateways.<name>.jwtAuth`. Политики маршрутов и бэкендов сохраняют обёртку `policies`.
4. Перенесите `routes` и `tcpRoutes` на верхний уровень. Добавьте каждому маршруту поле `gateways` с именем шлюза или `<gateway-name>/<listener-name>`, который он обслуживает.
5. Замените устаревшие `llm.port`, `llm.tls` и `mcp.port` шлюзом, к которому подключаются разделы `llm` и `mcp`.
6. Проверьте результат перед запуском.

   ```shell
   agentgateway -f config.yaml --validate-only
   ```
{{% /tab %}}
{{< /tabs >}}

> [!NOTE]
> Во время миграции можно сохранять `binds` и `gateways` в одном файле, если они не используют один и тот же порт.
