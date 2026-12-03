---
title: CEL в YAML и примеры выражений
weight: 2
description: Запись выражений CEL в конфигурации YAML и примеры для распространённых задач.
---

## CEL в YAML {#cel-in-yaml}

Выражения CEL в agentgateway обычно записываются как строковые значения YAML, что может вызывать путаницу. Строковые литералы внутри выражения необходимо экранировать дополнительными кавычками.

Все эти примеры представляют одно и то же выражение CEL — строковый литерал `"hello"`.

```yaml
doubleQuote: "'hello'"
doubleQuoteEscaped: "\"hello\""
singleQuote: '"hello"'
blockSingle: |
  'hello'
blockDouble: |
  "hello"
```

Все эти примеры представляют одно и то же выражение CEL — переменную `request`:

```yaml
doubleQuote: "request"
singleQuote: 'request'
block: |
  request
```

Стиль `block` часто наиболее удобен для чтения сложных выражений. Он также позволяет записывать выражения в несколько строк без экранирования кавычек.

## Примеры выражений {#example-expressions}

Ниже приведены примеры выражений для разных задач.

### Функция default {#default-function}

Функция `default` позволяет подставить запасное значение, если выражение не удаётся вычислить.

Запасное значение заголовка запроса на примере анонимного пользователя:

```
default(request.headers["x-user-id"], "anonymous")
```

Запасное значение вложенного объекта на примере светлой темы:

```
default(json(request.body).user.preferences.theme, "light")
```

Запасное значение утверждения {{< gloss "JWT (JSON Web Token)" >}}JWT{{< /gloss >}} на примере роли "user" по умолчанию:

```
default(jwt.role, "user")
```

### Журналы, трассировки и наблюдаемость {#logs}

```yaml
# Include logs where there was no response or there was an error
filter: |
   !has(response.code) || response.code > 299
fields:
  add:
    user.agent: 'request.headers["user-agent"]'
    # A static string. Note the expression is a string, and it returns a string, hence the double quotes.
    span.name: '"openai.chat"'
    # Cache-inclusive and consistent across providers. For the provider's own
    # count, use 'llm.providerInputTokens' instead.
    gen_ai.usage.prompt_tokens: 'llm.inputTokens'
    # Parse the JSON request body, and conditionally log...
    # * If `type` is sum, val1+val2
    # * Else, val3
    # Example JSON request: `{"type":"sum","val1":2,"val2":3,"val4":"hello"}`
    json.field: |
      json(request.body).with(b,
         b.type == "sum" ?
           b.val1 + b.val2 :
           b.val3
      )

```

{{< reuse "agw-docs/snippets/cel-upstream-calls-access-log.md" >}}

### Авторизация {#authorization}

```yaml
mcpAuthorization:
  rules:
  # Allow anyone to call 'echo'
  - 'mcp.tool.name == "echo"'
  # Only the test-user can call 'add'
  - 'jwt.sub == "test-user" && mcp.tool.name == "add"'
  # Any authenticated user with the claim `nested.key == value` can access 'printEnv'
  - 'mcp.tool.name == "printEnv" && jwt.nested.key == "value"'
```

Правила авторизации MCP определяют, какие инструменты, промпты и ресурсы клиент видит и какие может использовать. При запросе списка, например `tools/list`, правила выполняются один раз для каждого элемента ответа. На каждом выполнении `mcp.methodName` содержит метод получения списка, а поле цели, например `mcp.tool`, — соответствующий элемент. Если ни одно правило не разрешает элемент, он удаляется из списка. Поэтому правило, проверяющее только инструмент, например `mcp.tool.name == "echo"`, одновременно показывает `echo` в списке и разрешает его вызов. Чтобы разделить доступ к просмотру списка и вызовам, проверяйте в правиле `mcp.methodName`. Следующие правила позволяют каждому клиенту видеть все инструменты, но вызывать их может только `test-user`. Поскольку ни одно правило не соответствует методам промптов или ресурсов, они удаляются из списков, а запросы к ним, например `prompts/get` и `resources/read`, запрещаются.

```yaml
mcpAuthorization:
  rules:
  # Anyone can see every tool in the tools/list response
  - 'mcp.methodName == "tools/list"'
  # Only test-user can call tools
  - 'mcp.methodName == "tools/call" && jwt.sub == "test-user"'
```

Используйте `recurse("act")`, чтобы проверить каждого участника вложенной цепочки делегирования {{< gloss "JWT (JSON Web Token)" >}}JWT{{< /gloss >}}. Сначала функция возвращает исходное отображение. Затем она возвращает каждое вложенное отображение, переходя по указанному полю. Следующее правило требует, чтобы каждый участник делегирования был либо `agent-a`, либо `agent-b`.

```yaml
mcpAuthorization:
  rules:
  - require: 'has(jwt.act) && jwt.act.recurse("act").all(a, a.sub in ["agent-a", "agent-b"])'
```

Если указанного поля нет, `recurse("act")` останавливается. Если цепочка содержит `null`, список или другое значение, не являющееся отображением, выражение завершается ошибкой.

### Ограничение частоты запросов {#rate-limiting}

```yaml
remoteRateLimit:
   descriptors:
   # Rate limit requests based on a header, whether the user is authenticated, and a static value (used to match a specific rate limit rule on the rate limit server)
   - entries:
      - key: some-static-value
        value: '"something"'
      - key: organization
        # Without a fallback, a request without the header skips the whole descriptor.
        value: '"x-organization" in request.headers ? request.headers["x-organization"] : "unknown"'
      - key: authenticated
        value: 'has(jwt.sub)'
```

Если хотя бы одна запись дескриптора не вычисляется, например в запросе нет заголовка, весь дескриптор пропускается. Если дескрипторов не остаётся, запрос не ограничивается. См. [«Учёт запросов без поля»]({{< link-hextra path="/documentation/configuration/resiliency/rate-limits/#descriptor-fallbacks" >}}).
