---
title: Авторизация HTTP
weight: 10
description: "Задавайте правила allow, deny и require с помощью выражений CEL."
aliases:
  - ../http-authz/
---

Применяется к: {{< badge content="Слушатель" path="/documentation/configuration/listeners/">}} {{< badge content="Маршрут" path="/documentation/configuration/routes/">}} {{< badge content="Бэкенд" path="/documentation/configuration/backends/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

{{< gloss "Authorization (AuthZ)" >}}Авторизация{{< /gloss >}} HTTP позволяет разрешать или запрещать запросы по их свойствам с помощью [выражений CEL]({{< link-hextra path="/reference/cel/" >}}).

> [!NOTE]
> Проверяйте выражения CEL во встроенной [песочнице CEL]({{< link-hextra path="/reference/cel/playground/" >}}) веб-интерфейса agentgateway перед использованием в конфигурации.

Политики могут задавать правила `allow`, `deny` и `require`. Порядок проверки:
1. Если правил нет, запрос разрешается.
2. Если совпадает любое правило `deny`, запрос отклоняется.
3. Если любое правило `require` не совпадает, запрос отклоняется. Для продолжения должны совпасть все правила `require`.
4. Если совпадает любое правило `allow`, запрос разрешается.
5. Если ни одно правило не совпало, результат зависит от наличия правил `allow`:
   - Если правил `allow` нет, запрос разрешается: правила `deny` и `require` работают как список запретов, разрешая всё, что не заблокировано.
   - Если правила `allow` есть, запрос отклоняется: список разрешений пропускает только явно разрешённые запросы.

> [!WARNING]
> Невычислимое выражение CEL трактуется как `false`. Например, выражение может ссылаться на `jwt.aud`, когда запрос не содержит JWT. Результат зависит от типа правила:
> - Выражение `require`, вернувшее `false` или ошибку, отклоняет запрос (fail-closed).
> - Ошибка в выражении `deny` означает отсутствие совпадения, поэтому правило не отклоняет запрос (fail-open).
> - Ошибка в выражении `allow` означает отсутствие совпадения, поэтому правило не разрешает запрос.

Правила авторизации можно настроить через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют ту же политику `authorization`, что и пример **Упрощённая конфигурация (LLM)** на вкладке **Файл конфигурации**.

1. Создайте конфигурацию с моделью LLM без политики авторизации. Политику вы добавите через веб-интерфейс.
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
3. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите плитку **Authorization**.
4. Добавьте каждое из следующих правил. Для каждого нажмите **Add rule**, выберите действие в раскрывающемся списке и замените пример выражения в редакторе.

   | Действие | Выражение |
   |--------|------------|
   | **Allow** | `request.path == "/authz/public"` |
   | **Deny** | `request.path == "/authz/deny"` |
   | **Require** | `jwt.aud == "my-service"` |
   | **Allow** | `request.headers["x-allow"] == "true"` |

   {{< reuse-image src="img/ui-llm-policy-authorization.png" srcDark="img/ui-llm-policy-authorization-dark.png" alt="Панель политики авторизации с правилами allow, deny, require и allow" >}}

5. Нажмите **Save policy**.

Веб-интерфейс сохраняет каждое правило как объект с ключом `allow`, `deny` или `require`. Устаревшее строковое правило, например последнее на вкладке **Файл конфигурации**, сохраняется как `allow` с тем же поведением. Для предварительной проверки выражения нажмите **Playground** у правила, чтобы открыть песочницу CEL.

Политику авторизации также можно добавить в **MCP** > **Policies** или в разделе **Route policies** маршрута в **Traffic** > **Routes**.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    authorization:
      rules:
      - allow: 'request.path == "/authz/public"'
      - deny: 'request.path == "/authz/deny"'
      - require: 'jwt.aud == "my-service"'
      # legacy format; same as `allow: ...`
      - 'request.headers["x-allow"] == "true"'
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
    authorization:
      rules:
      - allow: 'request.path == "/authz/public"'
      - deny: 'request.path == "/authz/deny"'
      - require: 'jwt.aud == "my-service"'
      # legacy format; same as `allow: ...`
      - 'request.headers["x-allow"] == "true"'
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
    authorization:
      rules:
      - allow: 'request.path == "/authz/public"'
      - deny: 'request.path == "/authz/deny"'
      - require: 'jwt.aud == "my-service"'
      # legacy format; same as `allow: ...`
      - 'request.headers["x-allow"] == "true"'
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

### Правила require {#require-rules}

Тип `require` выражает обязательные условия яснее, чем двойное отрицание в `deny`, и запрещает запрос при ошибке. Например:

{{< tabs >}}
{{% tab name="UI" %}}
1. В панели политики **Authorization** нажмите **Add rule**.
2. Выберите **Require** в раскрывающемся списке правила.
3. Замените пример выражением `jwt.aud == "my-service"`.
4. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
authorization:
  rules:
  - require: 'jwt.aud == "my-service"'
```
{{% /tab %}}
{{< /tabs >}}

То же намерение можно попытаться выразить правилом `deny`:

```yaml
# NOT equivalent when jwt.aud is missing
authorization:
  rules:
  - deny: 'jwt.aud != "my-service"'
```

Эти правила одинаково работают при наличии JWT с утверждением аудитории, но различаются при его отсутствии. Без JWT значение `jwt.aud` не определено, и оба выражения возвращают ошибку:

- Ошибка выражения `require` отклоняет запрос (fail-closed).
- Ошибка выражения `deny` означает отсутствие совпадения и не отклоняет запрос (fail-open). Его могут разрешить другие правила.

Для обязательных условий, например наличия действительного утверждения аудитории во всех запросах, используйте `require`, которое отклоняет запрос при ошибке.

Для продолжения должны совпасть все правила `require`. Для `allow` достаточно одного совпадения.

## Авторизация после выбора бэкенда {#backend}

Политику `authorization` также можно задать на бэкенде: в поле `policies` бэкенда маршрута. Она выполняется после выбора бэкенда, поэтому для каждого бэкенда на одном маршруте можно задать разные правила. Политика `authorization` на маршруте выполняется до выбора бэкенда. Если задать обе политики, запрос должен пройти обе проверки.

```yaml
routes:
- backends:
  - host: localhost:8080
    policies:
      authorization:
        rules:
        - require: 'request.method != "POST"'
```

В этом примере запрос `POST` к маршруту отклоняется с ответом `403 Forbidden`. Остальные запросы направляются бэкенду. Используется правило `require`, поскольку правило `deny` не отклоняет запрос, если его выражение не удалось вычислить.

## Авторизация LLM {#llm-authorization}

В упрощённом режиме LLM авторизацию также можно задать на уровне политик через `llm.policies.authorization.rules`, требуя аутентификации каждого запроса к локальному слушателю, и на уровне модели через `llm.models[].authorization.rules`, ограничивая доступ к конкретной модели.

Правила `llm.models[].authorization.rules` используют ту же схему, что и авторизация маршрута:
- Строка CEL (устаревшая краткая форма `allow`).
- Объект с `allow`.
- Объект с `deny`.
- Объект с `require`.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют правила уровня модели с вкладки **Файл конфигурации** к модели `gpt-4`.

1. Создайте конфигурацию с моделью `gpt-4` без правил авторизации и запустите с ней agentgateway.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: gpt-4
       provider: openAI
       params:
         model: gpt-4o
         apiKey: "$OPENAI_API_KEY"
   ```
2. Откройте [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models) (**LLM** > **Models**) и нажмите значок **Edit model** у модели `gpt-4`.
3. Разверните **Advanced** > **Model policies** > **Authorization**.
4. Добавьте каждое из следующих правил. Для каждого нажмите **Add rule**, выберите действие в раскрывающемся списке и замените пример выражения в редакторе.

   | Действие | Выражение |
   |--------|------------|
   | **Require** | `jwt.aud == "llm-api"` |
   | **Deny** | `request.headers["x-org"] == "blocked"` |
   | **Allow** | `request.headers["x-org"] == "engineering"` |

   {{< reuse-image src="img/ui-llm-model-authorization.png" srcDark="img/ui-llm-model-authorization-dark.png" alt="Панель редактирования модели gpt-4 с политикой Authorization и правилами require, deny и allow" >}}

5. Нажмите **Apply authorization**, затем **Save model**.

Веб-интерфейс сохраняет последнее правило как `allow: request.headers["x-org"] == "engineering"` вместо устаревшей строки. Обе формы работают одинаково. Для добавления правил уровня политик в `llm.policies.authorization` откройте **LLM** > **Policies** и нажмите плитку **Authorization**. Добавьте правила через **Add rule** и нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
llm:
  models:
  - name: gpt-4
    provider: openAI
    params:
      model: gpt-4o
      apiKey: "$OPENAI_API_KEY"
    authorization:
      rules:
      - require: 'jwt.aud == "llm-api"'
      - deny: 'request.headers["x-org"] == "blocked"'
      - 'request.headers["x-org"] == "engineering"'
```
{{% /tab %}}
{{< /tabs >}}

Конечная точка моделей LLM (`/v1/models`) также защищена авторизацией. Модель не возвращается вызывающему клиенту, если он не удовлетворяет её правилам авторизации. Эта фильтрация независима от [`llm.models[].visibility`]({{< link-hextra path="/documentation/llm/virtual-models/#public-and-internal-models" >}}), определяющего, доступна ли модель напрямую или используется как внутренняя цель виртуальной модели.
