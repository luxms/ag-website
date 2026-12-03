---
title: Сопоставление запросов
weight: 9
description: "Сопоставляйте входящие запросы по пути, заголовкам, методам и параметрам запроса."
---

На основе схемы маршрута (полный список полей см. в [справочнике конфигурации]({{< link-hextra path="/reference/configuration/" >}}), а интеграцию с IDE — в [проверке схемы]({{< link-hextra path="/reference/configuration/validation/" >}})) можно настроить следующие условия {{< gloss "Matching" >}}сопоставления{{< /gloss >}} маршрутов HTTP или TCP.

Сопоставление запросов относится к конфигурации на основе маршрутов: маршруты и условия задаются в разделе `routes` верхнего уровня и привязываются к шлюзу. Упрощённая конфигурация `llm` поддерживает сопоставление моделей по заголовкам (`llm.models[].matches`), но пути, методы и параметры требуют конфигурации на основе маршрутов. Подробнее см. [Конфигурация на основе маршрутов]({{< link-hextra path="/documentation/llm/configuration-modes/" >}}).

## Маршруты HTTP {#http-routes}

Для маршрутов со [слушателями HTTP или HTTPS]({{< link-hextra path="/documentation/configuration/listeners/" >}}) доступны следующие условия. Они не применяются к [слушателям TLS]({{< link-hextra path="/documentation/configuration/listeners#tls-listeners" >}}), которые используют маршруты TCP и поддерживают только сопоставление имён хостов.

Если маршрут задаёт `hostnames`, agentgateway сопоставляет имя хоста запроса раньше пути, заголовков, метода и параметров. Сначала проверяются точные имена, затем совпадающие шаблоны имён, затем маршруты без `hostnames`. Приоритет по пути учитывается только внутри одной группы имён хостов.

### Сопоставление пути {#path-matching}

Сопоставляйте входящие запросы по пути одним из следующих способов.

Если условие пути не задано, по умолчанию подходят все пути (`/`).

| Тип         | Пример                               | Описание                                    |
|-------------|--------------------------------------|---------------------------------------------|
| Точное      | `{ "exact": "/foo/bar" }`            | Совпадает только с точным путём `/foo/bar`      |
| Префикс     | `{ "pathPrefix": "/foo" }`           | Совпадает с любым путём, начинающимся с `/foo`       |
| Регулярное выражение | `{ "regex": "/foo/[0-9]+" }`         | Сопоставляет полный путь с регулярным выражением |

> [!NOTE]
> В одном условии пути можно задать только одно из `exact`, `pathPrefix` или `regex`.

Регулярное выражение применяется ко всему пути запроса. Например, `/foo/[0-9]+` соответствует `/foo/123`, но не `/foo/123/bar`.

Настройте сопоставление пути через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить маршрут с условием пути в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают маршрут `api-exact` из примера **Точное сопоставление пути** вкладки **Файл конфигурации**.

1. Откройте **Traffic** > **Routes** и нажмите **Add route**.
2. Выберите **Gateway**, например `default`, и введите `api-exact` в **Name**.
3. Выберите **Exact** в **Path match**. Для других примеров выберите **Prefix** или **Regex**.
4. Введите `/api/v1/users` в **Path**.

   {{< reuse-image src="img/ui-matching-path.png" srcDark="img/ui-matching-path-dark.png" alt="Панель добавления маршрута api-exact с точным путём /api/v1/users" >}}

5. В **Backends** нажмите **Add backend** и введите `api.example.com:8080` в **Host**.
6. Нажмите **Save route**.

Для добавления условия пути существующему маршруту нажмите его значок **Edit route**. Веб-интерфейс изменяет только первую запись `matches`. Для дополнительных записей нажмите **Raw** (`<>`) в заголовке панели и измените YAML либо используйте вкладку **Файл конфигурации**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

{{< tabs >}}
{{< tab name="Точное сопоставление пути" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: api-exact
  matches:
  - path:
      exact: "/api/v1/users"
  backends:
  - host: api.example.com:8080
```
{{< /tab >}}
{{< tab name="Сопоставление префикса пути" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: api-prefix
  matches:
  - path:
      pathPrefix: "/api/v1"
  backends:
  - host: api.example.com:8080
```
{{< /tab >}}
{{< tab name="Сопоставление пути регулярным выражением" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: api-regex
  matches:
  - path:
      regex: "/api/v[0-9]+/users"
  backends:
  - host: api.example.com:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

### Нормализация путей перед сопоставлением {#normalize-paths}

По умолчанию маршрут сопоставляется с путём запроса в полученном виде. Чтобы нормализовать пути перед сопоставлением маршрута, вычислением политик и пересылкой бэкенду, задайте `frontendPolicies.http.normalize`. Настройка действует на все маршруты. См. [«Нормализация путей»]({{< link-hextra path="/documentation/configuration/security/path-normalization/" >}}) со списком правил, порядком их применения и условиями отклонения пути.

В следующем примере нормализуются повторяющиеся косые черты, сегменты с точками и незарезервированные символы в процентной кодировке. Маршрут `api-exact` соответствует только точному пути `/api/v1/users`. Он возвращает прямой ответ со значением `request.path`, то есть с нормализованным путём, который сопоставил agentgateway.

```yaml
# yaml-language-server: $schema=https://agentgateway.dev/schema/config
frontendPolicies:
  http:
    normalize:
    - mergeSlash
    - dotSegment
    - decodeUnreserved
gateways:
  default:
    port: 3000
routes:
- name: api-exact
  matches:
  - path:
      exact: "/api/v1/users"
  policies:
    directResponse:
      status: 200
      bodyExpression: '"Matched path: " + request.path'
```

| Поле | Описание |
| -- | -- |
| `frontendPolicies.http.normalize` | Правила нормализации. `mergeSlash` объединяет повторяющиеся косые черты, `dotSegment` обрабатывает сегменты `.` и `..`, а `decodeUnreserved` декодирует незарезервированные символы в процентной кодировке. Правила `dotSegment` и `decodeUnreserved` также отклоняют путь с некорректной процентной кодировкой или `%00`. |

Запустите agentgateway с конфигурацией из примера. Затем отправьте запросы к путям, которые после нормализации совпадут с `/api/v1/users`. Параметр `--path-as-is` запрещает curl обрабатывать сегменты `.` и `..` до отправки запроса.

```sh
curl -i --path-as-is http://localhost:3000/api//v1/./users
curl -i --path-as-is http://localhost:3000/api/v2/../v1/users
curl -i --path-as-is http://localhost:3000/api/%76%31/users
```

Пример вывода для каждого запроса:

```
HTTP/1.1 200 OK
content-length: 27

Matched path: /api/v1/users
```

Отправьте запрос с кодированным нулевым символом (`%00`) в пути. Agentgateway отклонит запрос.

```sh
curl -i --path-as-is http://localhost:3000/api/v1/users%00
```

Пример вывода:

```
HTTP/1.1 400 Bad Request
content-type: text/plain
content-length: 15

invalid request
```

### Сопоставление заголовков {#header-matching}

Сопоставляйте входящие запросы по их заголовкам HTTP.

- **Точное совпадение:**
  `{ "name": "Authorization", "value": { "exact": "Bearer token" } }`
- **Регулярное выражение:**
  `{ "name": "Authorization", "value": { "regex": "^Bearer .*" } }`

Настройте сопоставление заголовков через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Следующие действия создают маршрут `multi-header` из примера **Сопоставление нескольких заголовков** вкладки **Файл конфигурации**.

1. Откройте **Traffic** > **Routes** и нажмите **Add route**.
2. Выберите **Gateway**, введите `multi-header` в **Name** и `/api` в **Path**.
3. В **Headers** нажмите **Add header** для каждого условия заголовка.
   1. Введите имя `Authorization` и значение `^Bearer .*`. Нажмите **Regex** для сопоставления регулярным выражением.
   2. Введите имя `Content-Type` и значение `application/json`. Для точного совпадения оставьте **Regex** выключенным.

   {{< reuse-image src="img/ui-matching-headers.png" srcDark="img/ui-matching-headers-dark.png" alt="Панель маршрута multi-header с регулярным условием Authorization, точным условием Content-Type и бэкендом" >}}

4. В **Backends** нажмите **Add backend** и введите `api.example.com:8080` в **Host**.
5. Нажмите **Save route**.

Запрос должен соответствовать всем условиям заголовков списка. Веб-интерфейс изменяет только первую запись `matches`. Для дополнительных записей нажмите **Raw** (`<>`) в заголовке панели и измените YAML либо используйте вкладку **Файл конфигурации**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

{{< tabs >}}
{{< tab name="Точное сопоставление заголовка" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: auth-exact
  matches:
  - path:
      pathPrefix: "/api"
    headers:
    - name: "Authorization"
      value:
        exact: "Bearer abc123token"
  backends:
  - host: api.example.com:8080
```
{{< /tab >}}
{{< tab name="Сопоставление заголовка регулярным выражением" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: auth-regex
  matches:
  - path:
      pathPrefix: "/api"
    headers:
    - name: "Authorization"
      value:
        regex: "^Bearer .*"
  backends:
  - host: api.example.com:8080
```
{{< /tab >}}
{{< tab name="Сопоставление нескольких заголовков" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: multi-header
  matches:
  - path:
      pathPrefix: "/api"
    headers:
    - name: "Authorization"
      value:
        regex: "^Bearer .*"
    - name: "Content-Type"
      value:
        exact: "application/json"
  backends:
  - host: api.example.com:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

### Сопоставление методов {#method-matching}

Сопоставление можно ограничить выбранными HTTP-методами. Метод сопоставляется точно и с учётом регистра. Записывайте стандартные методы в верхнем регистре, например `GET` и `POST`. Маршрут с `method: get` не соответствует запросу `GET`.

```json
{ "method": { "method": "GET" } }
```

Настройте сопоставление методов через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Следующие действия создают маршрут `get-only` из примера **Сопоставление метода GET** вкладки **Файл конфигурации**.

1. Откройте **Traffic** > **Routes** и нажмите **Add route**.
2. Выберите **Gateway**, введите `get-only` в **Name** и `/api` в **Path**.
3. Введите `GET` в **Method**.

   {{< reuse-image src="img/ui-matching-method.png" srcDark="img/ui-matching-method-dark.png" alt="Панель маршрута get-only с путём /api и методом GET" >}}

4. В **Backends** нажмите **Add backend** и введите `api.example.com:8080` в **Host**.
5. Нажмите **Save route**.

Для отправки разных методов разным бэкендам добавьте маршрут для каждого метода. Веб-интерфейс изменяет только первую запись `matches`. Дополнительные записи добавьте через **Raw** (`<>`) в заголовке панели или вкладку **Файл конфигурации**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

{{< tabs >}}
{{< tab name="Сопоставление метода GET" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: get-only
  matches:
  - path:
      pathPrefix: "/api"
    method: "GET"
  backends:
  - host: api.example.com:8080
```
{{< /tab >}}
{{< tab name="Сопоставление метода POST" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: post-only
  matches:
  - path:
      pathPrefix: "/api/users"
    method: "POST"
  backends:
  - host: api.example.com:8080
```
{{< /tab >}}
{{< tab name="Разные бэкенды для методов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: read-operations
  matches:
  - path:
      pathPrefix: "/api/users"
    method: "GET"
  backends:
  - host: read-api.example.com:8080
- name: write-operations
  matches:
  - path:
      pathPrefix: "/api/users"
    method: "POST"
  backends:
  - host: write-api.example.com:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

### Сопоставление параметров запроса {#query-parameter-matching}

Сопоставляйте параметры запроса по точному значению или регулярному выражению.

- **Точное значение:**
  `{ "name": "version", "value": { "exact": "v1" } }`
- **Регулярное выражение:**
  `{ "name": "version", "value": { "regex": "^v[0-9]+$" } }`

Настройте сопоставление параметров через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Следующие действия создают маршрут `multi-query` из примера **Несколько параметров запроса** вкладки **Файл конфигурации**.

1. Откройте **Traffic** > **Routes** и нажмите **Add route**.
2. Выберите **Gateway**, введите `multi-query` в **Name** и `/api` в **Path**.
3. В **Query** нажмите **Add query** для каждого условия параметра.
   1. Введите имя параметра `version` и значение `v1`. Для точного совпадения оставьте **Regex** выключенным.
   2. Введите имя `format` и значение `^(json|xml)$`. Нажмите **Regex** для сопоставления регулярным выражением.

   {{< reuse-image src="img/ui-matching-query.png" srcDark="img/ui-matching-query-dark.png" alt="Панель маршрута multi-query с точным условием version, регулярным условием format и бэкендом" >}}

4. В **Backends** нажмите **Add backend** и введите `api.example.com:8080` в **Host**.
5. Нажмите **Save route**.

Запрос должен соответствовать всем условиям параметров списка. Веб-интерфейс изменяет только первую запись `matches`. Для дополнительных записей нажмите **Raw** (`<>`) в заголовке панели и измените YAML либо используйте вкладку **Файл конфигурации**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

{{< tabs >}}
{{< tab name="Точное сопоставление параметра" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: version-exact
  matches:
  - path:
      pathPrefix: "/api"
    query:
    - name: "version"
      value:
        exact: "v1"
  backends:
  - host: api-v1.example.com:8080
```
{{< /tab >}}
{{< tab name="Сопоставление параметра регулярным выражением" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: version-regex
  matches:
  - path:
      pathPrefix: "/api"
    query:
    - name: "version"
      value:
        regex: "^v[0-9]+$"
  backends:
  - host: api.example.com:8080
```
{{< /tab >}}
{{< tab name="Несколько параметров запроса" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: multi-query
  matches:
  - path:
      pathPrefix: "/api"
    query:
    - name: "version"
      value:
        exact: "v1"
    - name: "format"
      value:
        regex: "^(json|xml)$"
  backends:
  - host: api.example.com:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

### Объединение условий {#combined-matching}

Объедините несколько условий для более точного маршрута, как в следующем примере.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: comprehensive-match
  matches:
  - path:
      pathPrefix: "/api/v1"
    method: "GET"
    headers:
    - name: "Authorization"
      value:
        regex: "^Bearer .*"
    query:
    - name: "format"
      value:
        exact: "json"
  backends:
  - host: api.example.com:8080
```

### Сопоставление имён хостов HTTP {#http-hostname-matching}

Чтобы маршрут обслуживал запросы с одним из указанных имён в заголовке `Host`, задайте `hostnames`. Agentgateway игнорирует порт в заголовке `Host`. Имя, начинающееся с `*.`, соответствует поддоменам на любой глубине, но не самому домену. Например, `*.example.com` соответствует `shop.example.com` и `a.b.example.com`, но не `example.com`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: items-api
  hostnames:
  - api.example.com
  - api.example.org
  backends:
  - host: localhost:8080
- name: tenant-sites
  hostnames:
  - "*.example.com"
  backends:
  - host: localhost:8081
- name: health
  matches:
  - path:
      exact: /health
  policies:
    directResponse:
      body: ok
      status: 200
```

Agentgateway сопоставляет имя хоста до всех других условий. В примере запрос к `api.example.com/health` направляется на маршрут `items-api`, а не `health`, хотя путь `/health` конкретнее. Запрос к имени, которого нет ни у одного маршрута, например `example.com`, может совпасть только с маршрутом без `hostnames`. При отсутствии совпадения возвращается ответ `404`. Полный порядок см. в разделе [«Приоритет маршрутов»](#route-precedence).

### Приоритет маршрутов {#route-precedence}

Если подходят несколько маршрутов, запрос обслуживает маршрут с самым конкретным совпадением. Условия сравниваются в следующем порядке.

1. Имя хоста. Точное совпадение имени имеет приоритет над шаблоном, например `*.example.com`. Более длинный шаблон, например `*.api.example.com`, имеет приоритет над более коротким, например `*.example.com`. Совпадение по шаблону имеет приоритет над маршрутом без `hostnames`.
2. Тип сопоставления пути. `exact` приоритетнее `pathPrefix` или `regex`. Типы `pathPrefix` и `regex` имеют равный приоритет.
3. Длина пути. Длинный путь имеет приоритет над коротким. Для `regex` учитывается длина регулярного выражения, а не совпавшего пути. Поэтому длинное выражение `regex` может иметь приоритет над коротким `pathPrefix`.
4. Метод. Условие с `method` имеет приоритет над условием без него.
5. Число совпадающих заголовков. Большее число имеет приоритет.
6. Число совпадающих параметров запроса. Большее число имеет приоритет.

Совпадение метода приоритетнее совпадения заголовка. Например, один маршрут сопоставляет префикс `/headers` и заголовок `x-version: beta`, а другой — префикс `/headers` и метод `GET`. Запрос `GET` с `x-version: beta` попадёт на маршрут с методом. Только запросы с другими методами попадут на маршрут с заголовком. Чтобы для `GET` учитывался заголовок, добавьте `method: GET` и к маршруту с заголовком.

Если два совпадения равны на всех этапах, порядок маршрутов в файле конфигурации не гарантирует выбор нужного маршрута. Уточните одно из условий.

## Маршруты TCP {#tcp-routes}

Для маршрутов со [слушателями TCP]({{< link-hextra path="/documentation/configuration/routes#tcp-routes" >}}) доступны следующие условия сопоставления.

### Сопоставление имён хостов {#hostname-matching}

Сопоставляйте входящие запросы по имени хоста. Это используется преимущественно при завершении TLS.

Имена хостов сопоставляются без учёта регистра.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Предполагается наличие шлюза TCP `database-proxy`. О его создании см. [Слушатели TCP]({{< link-hextra path="/documentation/configuration/listeners/#tcp-listeners" >}}).

1. Откройте **Traffic** > **Routes** и нажмите **Add route**.
2. Выберите **TCP** в **Kind** и `database-proxy` в **Gateway**.
3. Введите `database-backend` в **Name** и `db.example.com` в **Hostnames**. Несколько имён разделяйте запятыми.
4. В **Backends** нажмите **Add backend** и введите `postgres.example.com:5432` в **Host**.

   {{< reuse-image src="img/ui-matching-tcp-hostname.png" srcDark="img/ui-matching-tcp-hostname-dark.png" alt="Панель маршрута TCP с шлюзом database-proxy, именем database-backend, хостом db.example.com и бэкендом postgres.example.com:5432" >}}

5. Нажмите **Save route**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  database-proxy:
    port: 5432
    protocol: TCP
tcpRoutes:
- name: database-backend
  gateways: [database-proxy]
  hostnames:
  - "db.example.com"
  backends:
  - host: postgres.example.com:5432
```
{{% /tab %}}
{{< /tabs >}}

### Маршрутизация к бэкендам {#backend-routing}

Направляйте соединения непосредственно бэкендам. Задайте несколько бэкендов и веса для балансировки.

Больший вес означает больше трафика. Каждое новое соединение TCP назначается бэкенду пропорционально весам.

В примере трафик распределяется между тремя бэкендами в соотношении 1:2:1: первый получает 25%, второй — 50%, третий — 25%.

По умолчанию вес равен 1. Бэкенды с весом 0 не получают трафик. Каждое входящее соединение TCP соответствует одному исходящему соединению с бэкендом и после установления остаётся привязанным к нему до закрытия.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Предполагается наличие шлюза TCP `redis-proxy`. О его создании см. [Слушатели TCP]({{< link-hextra path="/documentation/configuration/listeners/#tcp-listeners" >}}).

1. Откройте **Traffic** > **Routes** и нажмите **Add route**.
2. Выберите **TCP** в **Kind**, `redis-proxy` в **Gateway** и введите `redis-cluster` в **Name**.
3. В **Backends** трижды нажмите **Add backend**. Введите **Host** и **Weight** каждого бэкенда.
   * `redis-1.example.com:6379` с весом `1`
   * `redis-2.example.com:6379` с весом `2`
   * `redis-3.example.com:6379` с весом `1`

   {{< reuse-image src="img/ui-matching-tcp-weights.png" srcDark="img/ui-matching-tcp-weights-dark.png" alt="Панель маршрута TCP redis-cluster на шлюзе redis-proxy с тремя бэкендами весов 1, 2 и 1" >}}

4. Нажмите **Save route**.

Веб-интерфейс не записывает `weight: 1`, поскольку это стандартный вес.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  redis-proxy:
    port: 6379
    protocol: TCP
tcpRoutes:
- name: redis-cluster
  gateways: [redis-proxy]
  backends:
  - host: redis-1.example.com:6379
    weight: 1
  - host: redis-2.example.com:6379
    weight: 2
  - host: redis-3.example.com:6379
    weight: 1
```
{{% /tab %}}
{{< /tabs >}}
