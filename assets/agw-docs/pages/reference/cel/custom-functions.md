Определяйте пользовательские функции {{< gloss "CEL (Common Expression Language)" >}}Common Expression Language (CEL){{< /gloss >}}, чтобы повторно использовать логику выражений в политиках, преобразованиях, журналировании, трассировке и других настройках с поддержкой CEL. Пользовательская функция — это именованное выражение CEL, а не нативный код, поэтому её доступ к данным и модель безопасности совпадают с вызывающим выражением.

Пользовательские функции входят в статическую конфигурацию agentgateway. Они регистрируются при запуске процесса до компиляции остальных выражений CEL.

## Определение и вызов функции {#define-and-call-a-function}

Задайте `config.customFunctions` как блочную строку YAML. Каждое определение содержит имя, параметры в круглых скобках и одно выражение CEL в фигурных скобках.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  customFunctions: |
    isInternal() {
      request.headers["x-env"] == "internal"
    }

    callerTier(defaultTier) {
      default(request.headers["x-tier"], defaultTier)
    }
```

Вызывайте функции по имени из любого выражения CEL.

```yaml
policies:
  authorization:
    rules:
    - allow: 'isInternal()'
  transformations:
    request:
      add:
        x-caller-tier: 'callerTier("standard")'
```

Функция использует контекст CEL вызывающего выражения. Например, `request` в функции авторизации — это запрос, доступный соответствующей политике авторизации. Если функция читает `response`, вызывать её можно только на этапах, где доступно `response`. Контекст каждого этапа описан в разделе [Переменные и функции]({{< link-hextra path="/reference/cel/variables/" >}}).

## Повторное использование функций в политиках {#reuse-functions-across-policies}

Следующая конфигурация на основе маршрутов определяет две функции. Политика авторизации вызывает обе, а политика преобразования повторно использует `isInternal` для установки заголовка запроса.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  customFunctions: |
    isInternal() {
      request.headers["x-env"] == "internal"
    }

    this.hasTenantPrefix(tenant) {
      this.startsWith("/tenants/" + tenant + "/")
    }
gateways:
  default:
    port: 3000
routes:
- policies:
    authorization:
      rules:
      - allow: 'isInternal() || request.path.hasTenantPrefix("acme")'
    transformations:
      request:
        add:
          x-internal-request: 'string(isInternal())'
  backends:
  - host: localhost:8080
```

## Формы функций {#function-forms}

Выберите форму функции в соответствии с тем, как вы хотите вызывать выражение.

### Глобальные функции {#global-functions}

Глобальная функция может принимать ноль или более параметров.

```yaml
config:
  customFunctions: |
    hasHeader(name) {
      request.headers.contains(name)
    }

    between(value, minimum, maximum) {
      value >= minimum && value <= maximum
    }
```

Вызывайте эти функции как `hasHeader("x-tenant")` и `between(llm.inputTokens, 1, 4096)`. Переменные `llm` доступны только на маршрутах ИИ и LLM, поэтому вызов `between(llm.inputTokens, 1, 4096)` работает лишь в политике одного из таких маршрутов.

### Функции с получателем {#receiver-functions}

Добавьте к имени префикс `this.`, чтобы определить функцию с получателем. Значение перед именем функции доступно в её теле как `this`.

```yaml
config:
  customFunctions: |
    this.hasTenantPrefix(tenant) {
      this.startsWith("/tenants/" + tenant + "/")
    }
```

Вызывайте функцию как `request.path.hasTenantPrefix("acme")`.

### Функции с переменным числом аргументов {#variadic-functions}

Добавьте `...` к последнему параметру, чтобы принимать ноль или более завершающих аргументов. Функция получает их в виде списка CEL.

```yaml
config:
  customFunctions: |
    this.joined(prefix, parts...) {
      prefix + this + parts.join("")
    }
```

Например, `"gateway".joined("agent", "-", "docs")` возвращает `"agentgateway-docs"`.

### Вызов функций из других функций {#functions-that-call-functions}

Пользовательская функция может вызывать другую пользовательскую функцию, в том числе определённую далее в блоке.

```yaml
config:
  customFunctions: |
    canAccessTenant(tenant) {
      isInternal() || request.path.hasTenantPrefix(tenant)
    }

    isInternal() {
      request.headers["x-env"] == "internal"
    }

    this.hasTenantPrefix(tenant) {
      this.startsWith("/tenants/" + tenant + "/")
    }
```

## Проверка и тестирование функций {#validate-and-test-functions}

Проверьте всю конфигурацию перед запуском agentgateway.

```sh
agentgateway -f config.yaml --validate-only
```

Проверяются сами определения: имена, параметры и граф вызовов. Не проверяется, доступны ли в каждом месте вызова переменные, которые читает функция. Этот вид ошибок описан в разделе [Переменные контекста не проверяются](#context-variables-are-not-validated).

После запуска agentgateway с этой конфигурацией пользовательские функции доступны и на [площадке CEL]({{< link-hextra path="/reference/cel/playground/" >}}). На ней можно задать контекст запроса и вычислять отдельные вызовы, например `isInternal()`.

Поскольку `config.customFunctions` — статическая настройка, после добавления, удаления или изменения определения перезапустите agentgateway. Динамически обновлённая политика может вызывать существующую пользовательскую функцию, но не может зарегистрировать новую.

## Ограничения имён и вычисления {#naming-and-evaluation-constraints}

Следующие ограничения проверяются при регистрации функций — как при запуске, так и при проверке `--validate-only`. Конфигурация, нарушающая любое из них, отклоняется с ошибкой.

| Ограничение | Поведение |
| -- | -- |
| Имена и параметры | Используйте буквы ASCII, цифры и символы подчёркивания. Первым символом должна быть буква или символ подчёркивания. |
| `this` | Зарезервировано для значений получателя; не может быть именем функции или параметром. |
| Повторяющиеся имена | Нельзя определять одно имя несколько раз, даже с разными параметрами. Функция с получателем регистрируется под именем без префикса, поэтому `example()` и `this.example()` конфликтуют. |
| Встроенные имена | Пользовательская функция не может заменить встроенную функцию CEL или agentgateway. |
| Параметры с переменным числом аргументов | Таким может быть только последний параметр, и у функции может быть только один такой параметр. |
| Рекурсия | Прямая и косвенная рекурсия не поддерживается. |

### Переменные контекста не проверяются {#context-variables-are-not-validated}

> [!WARNING]
> Ни при запуске, ни при `--validate-only` не проверяется доступность переменных функции в месте её вызова. Несоответствие обнаруживается только при поступлении запроса, который завершается ошибкой.

Следующая конфигурация проходит `--validate-only` и успешно запускается, хотя при выполнении политики авторизации `response` недоступно.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  customFunctions: |
    wasOk() {
      response.code == 200
    }
gateways:
  default:
    port: 3000
routes:
- policies:
    authorization:
      rules:
      - allow: 'wasOk()'
  backends:
  - host: localhost:8080
```

Каждый запрос к этому маршруту не проходит правило `allow` и получает ответ `403`, поскольку выражение не может разрешить `response`. В журналах запуска эта проблема не отражается.

Прежде чем вызывать функцию из новой политики, убедитесь, что все читаемые ею переменные доступны на этапе этой политики. Переменные каждого этапа описаны в разделе [Переменные и функции]({{< link-hextra path="/reference/cel/variables/" >}}).

## Справочник {#reference}

Все встроенные функции и переменные контекста перечислены в разделе [Переменные и функции]({{< link-hextra path="/reference/cel/variables/" >}}). Схема поля `config.customFunctions` приведена в [обозревателе схемы конфигурации]({{< link-hextra path="/reference/configuration/schema/" >}}).
