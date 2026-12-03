---
title: Аутентификация по ключу API
weight: 20
description: "Аутентифицируйте запросы по API-ключам с настраиваемыми режимами проверки."
aliases:
  - ../apikey-authn/
---

Применяется к: {{< badge content="Слушатель" path="/documentation/configuration/listeners/">}} {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

{{< gloss "API Key" >}}API-ключ{{< /gloss >}} позволяет выполнять {{< gloss "Authentication (AuthN)" >}}аутентификацию{{< /gloss >}} запросов на основе ключа, предоставленного пользователем.

> [!TIP]
> Эта политика проверяет подлинность входящих запросов. Как добавлять ключи API к исходящим запросам, см. в разделе [«Аутентификация на бэкенде»]({{< link-hextra path="/documentation/configuration/security/backend-authn/" >}}).
>
> Перед пересылкой запроса agentgateway удаляет проверенный ключ API, если политика не читает его с помощью [выражения CEL](#expression-location). Для трафика LLM выдавайте клиентам виртуальные ключи, а ключи провайдера храните на шлюзе. См. [«Виртуальные ключи»]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}).

> [!WARNING]
> Журнал доступа шлюза по-прежнему записывает ключ API, если клиент передал его в параметре запроса. Поле журнала `http.path` содержит исходный путь вместе со строкой запроса. Чтобы ключ не попадал в журнал, замените `http.path` путём без строки запроса, как показано в следующей политике фронтенда. Значение `request.path` содержит путь после перезаписи URL. Если маршрут перезаписывает путь, в журнал попадёт новый путь.
>
> ```yaml
> frontendPolicies:
>   accessLog:
>     remove:
>     - http.path
>     add:
>       path: request.path
> ```

## Настройка аутентификации по API-ключу {#configure-api-key-authentication}

Для аутентификации по API-ключу настройте список действительных ключей и при необходимости связанные с ними метаданные.

Аутентификация поддерживает три режима:
* **Strict**: запрос должен содержать действительный API-ключ.
* **Optional** (по умолчанию): если API-ключ присутствует, он проверяется.
  *Внимание*: этот режим разрешает запросы без API-ключа!
* **Permissive**: запросы никогда не отклоняются. Режим полезен для использования утверждений на следующих этапах, например авторизации или журналирования.
  *Внимание*: этот режим разрешает запросы без API-ключа!

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    apiKey:
      mode: strict
      keys:
      - key: sk-testkey-1
        metadata:
          user: test
          role: admin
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
    apiKey:
      mode: strict
      keys:
      - key: sk-testkey-1
        metadata:
          user: test
          role: admin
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
    apiKey:
      mode: strict
      keys:
      - key: sk-testkey-1
        metadata:
          user: test
          role: admin
routes:
- backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}

Последующие политики могут использовать метаданные API-ключа. Например, преобразование на уровне маршрута может задать заголовок `x-authenticated-user` с аутентифицированным пользователем из метаданных ключа.

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    apiKey:
      mode: strict
      keys:
      - key: sk-testkey-1
        metadata:
          user: test
          role: admin
    transformations:
      request:
        set:
          x-authenticated-user: apiKey.user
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
    apiKey:
      mode: strict
      keys:
      - key: sk-testkey-1
        metadata:
          user: test
          role: admin
    transformations:
      request:
        set:
          x-authenticated-user: apiKey.user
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
    apiKey:
      mode: strict
      keys:
      - key: sk-testkey-1
        metadata:
          user: test
          role: admin
routes:
- policies:
    transformations:
      request:
        set:
          x-authenticated-user: apiKey.user
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}

## Хранение хеша ключа {#key-hash}

Используйте `keyHash`, чтобы не хранить ключи API в файле конфигурации. Поле принимает хеш SHA-256 ключа вместо самого ключа. Запишите `sha256:` и следующие за префиксом 64 шестнадцатеричных символа хеша. Клиенты по-прежнему отправляют сам ключ. Agentgateway вычисляет хеш полученного ключа и сравнивает два хеша. Если клиент отправит хеш вместо ключа, запрос будет отклонён.

Чтобы вычислить `keyHash` ключа, выполните следующую команду. Она выводит хеш с префиксом `sha256:`.

{{< tabs >}}
{{< tab name="macOS" >}}
```sh
printf '%s' 'sk-testkey-1' | shasum -a 256 | awk '{print "sha256:" $1}'
```
{{< /tab >}}
{{< tab name="Linux" >}}
```sh
printf '%s' 'sk-testkey-1' | sha256sum | awk '{print "sha256:" $1}'
```
{{< /tab >}}
{{< /tabs >}}

Пример вывода:

```
sha256:ca7dd5b04082ec2bf02bd273b75030ef8318f57cf2faba1f56926c12145b3541
```

Затем замените запись `key` записью `keyHash`. В ней можно задать те же `metadata`, что и в записи `key`.

```yaml
apiKey:
  mode: strict
  keys:
  - keyHash: "sha256:ca7dd5b04082ec2bf02bd273b75030ef8318f57cf2faba1f56926c12145b3541"
    metadata:
      user: test
      role: admin
```

При загрузке конфигурации agentgateway отклоняет `keyHash` в другом формате, например хеш без префикса `sha256:`. Чтобы обнаружить ошибку до применения изменений, выполните `agentgateway --validate-only -f config.yaml`.

## Чтение ключа из другого источника {#location}

По умолчанию agentgateway читает ключ API из заголовка `Authorization`. Ключом служит часть значения после префикса `Bearer `. После проверки ключа agentgateway удаляет весь заголовок `Authorization` перед пересылкой запроса. Чтобы читать ключ из другого источника, задайте для поля `location` политики `apiKey` ровно один из следующих вариантов.

| Вариант | Описание |
| --- | --- |
| `header` | Читает ключ из заголовка, заданного полем `name`. Чтобы убрать префикс из значения, например `Bearer `, задайте `prefix`. Префикс сопоставляется без учёта регистра. Если значение заголовка начинается иначе, agentgateway считает, что ключа нет. Без `prefix` ключом служит всё значение заголовка. |
| `queryParameter` | Читает ключ из параметра запроса, заданного полем `name`. |
| `cookie` | Читает ключ из cookie, заданной полем `name`. |
| `expression` | Читает ключ из результата выражения CEL. Agentgateway не удаляет такой ключ. См. [«Удаление ключа, прочитанного выражением CEL»](#expression-location). |

Если задано `location`, agentgateway читает ключ только из указанного источника и игнорирует ключ в заголовке `Authorization`. После проверки agentgateway удаляет ключ из настроенного источника перед пересылкой запроса. В следующем примере ключ читается из заголовка `x-api-key`.

```yaml
apiKey:
  mode: strict
  location:
    header:
      name: x-api-key
  keys:
  - key: sk-testkey-1
```

## Удаление ключа, прочитанного выражением CEL {#expression-location}

Если политика `apiKey` читает ключ из источника `expression` с выражением CEL, agentgateway не удаляет ключ и бэкенд получает его. Чтобы убрать ключ, читайте его из источника `header` или удалите заголовок преобразованием запроса. См. [«Учётные данные из выражения CEL»]({{< link-hextra path="/documentation/configuration/security/backend-authn/#expression-location" >}}).

## Бюджеты LLM и доступ к моделям {#llm-budgets-and-model-access}

Создание хешированных ключей LLM и управление их ограничениями во время работы описаны в разделе [Настройка виртуальных ключей (agctl)]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/#agctl" >}}). Команда `agctl standalone keys` управляет ключами в `llm.policies.apiKey.keys`. Политика API-ключей, применённая непосредственно к HTTP-маршруту или конфигурации MCP, остаётся частью содержащего её ресурса.

Запись API-ключа может содержать два поля для трафика LLM. Поле `budgets` задаёт бюджет расходов для ключа. Поле `allowedModels` ограничивает модели верхнего уровня, которые ключ может запрашивать. Серверные инструменты провайдера, например Anthropic advisor, могут использовать модели вне списка. Оба поля работают с записями `key` и `keyHash`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  database:
    url: sqlite://budgets.db
llm:
  policies:
    apiKey:
      mode: strict
      keys:
      - key: sk-testkey-1
        metadata:
          name: team-a
          user: test
        allowedModels:
        - "gpt-5*"
        - claude-sonnet-5
        budgets:
        - name: daily-spend
          limit:
            unit: USD
            amount: 50
          window:
            rolling: 24h
          onBudgetExceeded: Block
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```

| Параметр | Описание |
| -- | -- |
| `allowedModels` | Шаблоны имён моделей для сопоставления с моделью верхнего уровня в запросе. Каждая запись — точное имя или шаблон с одним символом подстановки `*`. Не задавайте поле, чтобы не ограничивать ключ, или задайте пустой список для запрета всех моделей. Поле не проверяет модели, используемые серверными инструментами провайдера. Нельзя сочетать `*` с другим шаблоном. |
| `budgets` | Список бюджетов, которые учитываются независимо после каждого ответа LLM. |
| `budgets[].name` | Имя бюджета внутри ключа. Оно должно быть уникальным среди бюджетов этого ключа. |
| `budgets[].limit.unit` | `USD` ограничивает фактическую стоимость, `Tokens` — использование токенов. |
| `budgets[].limit.amount` | Максимальное использование бюджета. Для `Tokens` требуется целое число. Для `USD` допускается до девяти знаков после запятой. |
| `budgets[].window` | Необязательный блок окна учёта. Не задавайте его, если использование должно накапливаться без сброса. |
| `budgets[].window.rolling` | Длина фиксированного окна учёта, например `1h`, `24h` или `30d`. Окна отсчитываются от эпохи Unix, а не от первого запроса ключа. |
| `budgets[].onBudgetExceeded` | `Block` отклоняет запросы с `429` после превышения лимита; `Audit` фиксирует превышение и разрешает запрос. |

Только для `budgets` действуют два требования. Если любое не выполнено, agentgateway не запускается:

- Конфигурация должна задавать `config.database.url`: agentgateway хранит счётчики бюджетов в базе данных. Одного `config.logging.database.url` недостаточно: это поле настраивает только журналирование запросов. Подробнее см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).
- Для каждого ключа с бюджетом нужно задать `metadata.name`, идентифицирующее ключ в счётчиках бюджетов, журналах и административном API.

Для `allowedModels` эти требования не действуют, поэтому поле можно использовать без базы данных.

Пошаговый пример применения обоих полей и проверки результатов см. в разделе [Бюджеты в долларах или токенах для отдельных ключей]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/per-key/" >}}).
