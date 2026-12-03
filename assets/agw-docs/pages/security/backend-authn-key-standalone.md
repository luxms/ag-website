## О методах {#about}

Используйте следующие методы аутентификации для отправки статических учётных данных бэкенду. Клиент уже может отправлять ожидаемые бэкендом учётные данные. В противном случае agentgateway должен предоставить собственные.

* **Статический ключ** (`key`) отправляет заданное вами значение непосредственно из конфигурации или из файла на диске.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}} Также можно [вычислить значение из запроса](#key-expression) выражением CEL.{{< /version >}}
* **Сквозная передача** (`passthrough`) отправляет JWT, полученный от клиента.
* **Дополнительные учётные данные** (`credentials`) добавляет один или несколько наборов учётных данных, каждый в своё место, самостоятельно или вместе с одним из двух других методов.

По умолчанию все они записывают учётные данные в заголовок `Authorization` с префиксом `Bearer `. Поле `location` меняет место записи.

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

## Статические ключи {#static-keys}

Чтобы добавить статический ключ в качестве значения `Authorization`, используйте `key`:

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    backendAuth:
      key:
        value: $MY_API_KEY
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< tab name="Конфигурация с маршрутизацией" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8080
    policies:
      backendAuth:
        key:
          value: $MY_API_KEY
```
{{< /tab >}}
{{< /tabs >}}

В остальных примерах на странице показана только политика `backendAuth`. Назначайте её бэкенду в `backends[].policies`, как в полном примере выше.

## Чтение ключа из файла {#read-the-key-from-a-file}

Ключи также можно добавлять, указывая путь к файлу.

```yaml
backendAuth:
  key:
    value:
      file: /path/to/my/key
```

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
## Вычисление ключа из запроса {#key-expression}

Вместо фиксированного значения можно вычислять учётные данные для каждого запроса выражением [CEL]({{< link-hextra path="/reference/cel/" >}}). Задайте `expression` вместо `value`. Например, политика {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[внешней авторизации]({{< link-hextra path="/documentation/configuration/security/authorization/external-authz/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[внешней авторизации]({{< link-hextra path="/documentation/configuration/security/external-authz/" >}}){{< /version >}} может вернуть токен бэкенда в метаданных, а выражение прочитает его из переменной `extauthz`.

```yaml
backendAuth:
  key:
    # The extAuthz policy on this route sets backend_token in its metadata.
    expression: extauthz.backend_token
```

Перед использованием выражения учитывайте следующее:

* Задайте ровно одно из полей `value` или `expression`. При наличии обоих или отсутствии обоих проверка конфигурации завершается ошибкой.
* Выражение должно возвращать строку. Если оно завершается ошибкой или возвращает другой тип, agentgateway не отправляет учётные данные и удаляет существующее значение из целевого места. Например, для места по умолчанию — заголовка `Authorization` — agentgateway удаляет заголовок `Authorization`, отправленный клиентом. Заголовок клиента не используется как запасной вариант. Подробнее см. [Изменение места записи учётных данных](#change-the-credential-location).
* Поле `location` работает так же, как для статического значения.
* Бэкенд, доступный agentgateway через туннель, не поддерживает `expression`. Запросы к такому бэкенду завершаются ошибкой.
{{% /version %}}

## Изменение места записи учётных данных {#change-the-credential-location}

По умолчанию agentgateway записывает учётные данные в заголовок `Authorization` с префиксом `Bearer `. Чтобы записывать их в другое место, задайте поле `location`.

{{< tabs >}}
{{% tab name="Другой заголовок" %}}
Для другого имени заголовка используйте поле `location`, как показано в примере.

```yaml
backendAuth:
  key:
    value: $MY_API_KEY
    location:
      # Send as a request header (default)
      header:
        name: authorization
        prefix: "Bearer "
```
{{% /tab %}}
{{% tab name="Параметр запроса" %}}
```yaml
backendAuth:
  key:
    value: $MY_API_KEY
    location:
      # Send as a query parameter
      queryParameter:
        name: api_key
```
{{% /tab %}}
{{% tab name="Cookie" %}}
```yaml
backendAuth:
  key:
    value: $MY_API_KEY
    location:
      # Send as a cookie
      cookie:
        name: api_key
```
{{% /tab %}}
{{< /tabs >}}

## Сквозная передача учётных данных клиента {#pass-through-client-credentials}

Любая входящая аутентификация по умолчанию удаляет исходные учётные данные из запроса перед передачей бэкенду. Это относится к {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}}, {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[API-ключам]({{< link-hextra path="/documentation/configuration/security/authentication/apikey-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[API-ключам]({{< link-hextra path="/documentation/configuration/security/apikey-authn/" >}}){{< /version >}} и {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[базовой аутентификации]({{< link-hextra path="/documentation/configuration/security/authentication/basic-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[базовой аутентификации]({{< link-hextra path="/documentation/configuration/security/basic-authn/" >}}){{< /version >}}. Для передачи исходных учётных данных бэкенду используйте метод `passthrough`.

```yaml
backendAuth:
  passthrough: {}
```

Метод передаёт только JWT. Он повторно отправляет токен, проверенный политикой {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[аутентификации JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}} на маршруте. API-ключи и данные базовой аутентификации остаются удалёнными: `passthrough` не восстанавливает их.

У метода `passthrough` нет поля для источника учётных данных, поскольку agentgateway вообще не читает их из запроса. Он повторно отправляет токен, уже проверенный политикой `jwtAuth`. Поэтому источник определяется полем `location` этой политики; по умолчанию это заголовок `Authorization`.

Поле `location` метода `passthrough` управляет только местом записи токена в запросе к бэкенду. Оно может отличаться от места, в котором клиент отправил токен.

```yaml
backendAuth:
  passthrough:
    location:
      header:
        name: x-forwarded-token
```

> [!NOTE]
> Предпочитайте `passthrough` полю `preserveToken` политики `jwtAuth`. Оба способа доставляют токен бэкенду. Однако `preserveToken` оставляет токен на исходном месте, где его могут читать все последующие политики. Метод `passthrough` добавляет токен повторно только в запрос, отправляемый бэкенду.

## Отправка нескольких учётных данных {#send-more-than-one-credential}

Некоторые бэкенды требуют несколько учётных данных в одном запросе, например bearer-токен и ключ подписки. Для этого используется список `credentials`. В каждой записи указываются `location` и источник учётных данных.{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} Источником служит `key` или `expression`.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} Источником служит `key`, `expression` или токен Google Cloud (`gcp`).{{< /version >}} Список независим от основного метода. Его можно задавать отдельно или вместе с ним.

```yaml
backendAuth:
  key:
    value: $MY_API_KEY
  credentials:
  - location:
      header:
        name: x-tenant-key
    key: $MY_TENANT_KEY
  - location:
      queryParameter:
        name: subscription
    key:
      file: /etc/agentgateway/subscription-key
```

Политика в примере отправляет три набора учётных данных в каждом запросе: заголовок `Authorization` из `key`, заголовок `x-tenant-key` и параметр запроса `subscription`.

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" %}}
Для основного ключа поддерживается сокращение `key: <value>` вместо `key: {value: <value>}`. Сокращённая форма работает с `credentials` в том же блоке `backendAuth`, как показано в примере. Проверка конфигурации отклоняет неизвестные поля внутри `backendAuth`, например опечатку `credentails`. Сообщение ошибки — `data did not match any variant of untagged enum BackendAuthCompat`.

```yaml
backendAuth:
  key: main-key
  credentials:
  - location:
      header:
        name: x-extra-credential
    key: extra-key
```
{{% /version %}}

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Поле | Описание |
| -- | -- |
| `credentials[].location` | Обязательное место записи учётных данных. Задайте ровно одно из `header`, `queryParameter` или `cookie`. Каждая запись содержит собственное место. |
| `credentials[].key` | Значение учётных данных в конфигурации или в файле `{file: <path>}`.{{< version include-if="1.6.x" >}} Обязательное поле.{{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} Обязательно без `expression`. Задайте только одно поле.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} Обязательно без `expression` или `gcp`. Задайте ровно одно из полей `key`, `expression` или `gcp`.{{< /version >}} |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
| `credentials[].expression` | Выражение CEL, вычисляющее значение учётных данных из запроса.{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} Обязательно без `key`. Задайте только одно поле.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} Обязательно без `key` или `gcp`. Задайте ровно одно из полей `key`, `expression` или `gcp`.{{< /version >}} Действуют правила из раздела [«Вычисление ключа из запроса»](#key-expression). Если выражение не вычисляется, место записи очищается. |{{< /version >}}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Например, следующая запись отправляет утверждение `sub` проверенного JWT в заголовке `x-user-id`.

```yaml
backendAuth:
  credentials:
  - location:
      header:
        name: x-user-id
    expression: jwt.sub
```
{{% /version %}}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" %}}

Список также позволяет получить токен Google Cloud для одного заголовка, пока основной метод аутентификации передаёт другие учётные данные. Этот вариант подходит для бэкенда за Google Cloud Identity-Aware Proxy (IAP). Бэкенд может получить JWT клиента в `Authorization`, а ID-токен Google — в `Proxy-Authorization`.

```yaml
backendAuth:
  passthrough: {}
  credentials:
  - location:
      header:
        name: Proxy-Authorization
        prefix: "Bearer "
    gcp:
      type: idToken
      audience: iap-client-id
```

{{< reuse "agw-docs/snippets/review-table.md" >}}
| Поле | Описание |
| --- | --- |
| `credentials[].gcp` | Получает токен доступа или ID-токен Google Cloud и записывает его в `credentials[].location`. Задайте ровно одно из полей `credentials[].key`, `credentials[].expression` или `credentials[].gcp`. |
| `credentials[].gcp.type` | Тип токена Google. Для большинства сервисов Google задайте `accessToken`, для IAP и Cloud Run — `idToken`. |
| `credentials[].gcp.audience` | Необязательное утверждение `aud` ID-токена. Применяется только с `idToken`. По умолчанию используется имя хоста бэкенда. Для IAP задайте идентификатор клиента OAuth в IAP. |
| `credentials[].gcp.credential` | Учётные данные Google в формате JSON, совместимом с ADC: встроенные или в виде `{file: <path>}`. Необязательное поле. Если оно не задано, используются учётные данные рабочей среды. |

{{% /version %}}

> [!NOTE]
> Список `credentials` не поддерживается для бэкенда, доступного agentgateway через туннель. Такой бэкенд поддерживает только метод `key`.
