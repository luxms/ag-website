## Выбор способа предоставления моделей {#choose-how-to-expose-models}

Клиенты выбирают модель полем `model` запроса. Выберите шаблон сопоставления, определяющий доступные модели и их имена.

{{% conditional-text include-if="standalone" %}}Каждый шаблон задаёт поле `name` записи `llm.models`.{{% /conditional-text %}}{{% conditional-text include-if="kubernetes" %}}Каждый шаблон задаёт запрашиваемое клиентами имя в `{{< reuse "agw-docs/snippets/agentgatewaymodel.md" >}}`. Для шаблона задайте `spec.match.model`. Иначе не задавайте `spec.match`, чтобы точно сопоставлять `metadata.name`.

Подробнее об API см. [О моделях]({{< link-hextra path="/documentation/llm/models/about/" >}}). Для конфигураций с {{< reuse "agw-docs/snippets/backend.md" >}} и `HTTPRoute` см. [Псевдонимы моделей]({{< link-hextra path="/documentation/llm/alias/" >}}).{{% /conditional-text %}}

| Шаблон | Пример | Число записей | Назначение |
|---------|---------|---------------------|-------------|
| [Префикс провайдера](#provider-prefix) (рекомендуется) | `openai/*` | Одна на провайдера | Предоставить все модели с именами, указывающими провайдера. |
| [Точное имя модели](#exact-model-name) | `gpt-5.6-luna` | Одна на модель | Разрешить только явно перечисленные модели. |
| [Префикс без провайдера](#prefix-without-a-provider) | `gpt-*`, `claude-*` | Одна на семейство моделей | Использовать обычные имена с одним провайдером на семейство. |
| [Универсальный шаблон](#catch-all) | `*` | Одна | Предоставить все модели одного провайдера{{% conditional-text include-if="standalone" %}}, либо использовать как резервный вариант для имён без совпадений{{% /conditional-text %}}. |
| [Собственное имя модели](#custom-model-name) | `fast`, `support-bot` | Одна на имя | Менять реальную модель без обновления клиентов. |

{{% conditional-text include-if="standalone" %}}Приоритеты при сочетании шаблонов см. в разделе [Объединение шаблонов](#combine-patterns).{{% /conditional-text %}}

### Префикс провайдера {#provider-prefix}

Сопоставляйте имена с префиксом провайдера, например `openai/gpt-5-mini`, и удаляйте префикс перед отправкой. Одна запись предоставляет все модели провайдера, включая новые.

{{% conditional-text include-if="standalone" %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте **LLM** > **Models** в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
2. В списке **Provider** выберите **OpenAI**. Веб-интерфейс заполнит **Incoming model match** значением `openai/*`.
3. В **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`. Переменная должна быть задана в окружении agentgateway, иначе сохранение завершится ошибкой.
4. В **Outgoing model** убедитесь, что выбрано **Strip openai/**. Этот вариант записывает преобразование `stripPrefix("openai/")`.

   {{< reuse-image src="img/ui-llm-model-prefixed.png" srcDark="img/ui-llm-model-prefixed-dark.png" alt="Панель добавления модели с OpenAI, стандартным шаблоном openai/*, переменной OPENAI_API_KEY и Strip openai/ для исходящей модели" >}}

5. Нажмите **Save model**.
6. Повторите шаги с провайдером **Anthropic** и переменной `ANTHROPIC_API_KEY`. Веб-интерфейс заполнит `anthropic/*` и выберет **Strip anthropic/**.

Веб-интерфейс записывает провайдеров как `openai` и `anthropic`. Agentgateway принимает оба написания.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/llm/model-patterns/provider-prefix-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/standalone/llm/model-patterns/provider-prefix-config.md" >}}
{{% /version %}}
{{% /conditional-text %}}
{{% conditional-text include-if="kubernetes" %}}
```yaml
apiVersion: agentgateway.dev/v1alpha1
kind: {{< reuse "agw-docs/snippets/agentgatewaymodel.md" >}}
metadata:
  name: openai
  namespace: {{< reuse "agw-docs/snippets/namespace.md" >}}
spec:
  parentRefs:
  - group: gateway.networking.k8s.io
    kind: Gateway
    name: agentgateway-proxy
    sectionName: http
  match:
    model: "openai/*"
  provider: OpenAI
  policies:
    auth:
      secretRef:
        name: openai-secret
    transformations:
    - field: model
      expression: 'llmRequest.model.stripPrefix("openai/")'
```

Создайте такой ресурс для каждого провайдера, например `anthropic/*` с `provider: Anthropic`.
{{% /conditional-text %}}

Конечная точка `/v1/models` перечисляет имена с префиксами из [каталога моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}), например `openai/gpt-5-mini`.

Для ограничения доступа перечислите [точные имена моделей](#exact-model-name){{% conditional-text include-if="standalone" %}}, либо задайте шаблоны ключей, например `openai/gpt-5*`, через {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[`allowedModels`]({{< link-hextra path="/documentation/configuration/security/authentication/apikey-authn/#llm-budgets-and-model-access" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[`allowedModels`]({{< link-hextra path="/documentation/configuration/security/apikey-authn/#llm-budgets-and-model-access" >}}){{< /version >}}{{% /conditional-text %}}.

### Точное имя модели {#exact-model-name}

Сопоставляйте одно имя и передавайте его без изменений. Добавьте запись для каждой разрешённой клиентам модели.

{{% conditional-text include-if="standalone" %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте **LLM** > **Models** и нажмите **Add model**.
2. В списке **Provider** выберите **OpenAI**.
3. Замените **Incoming model match** на `gpt-5.6-luna`.
4. В **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`.
5. В **Outgoing model** убедитесь, что выбрано **Incoming model**.

   {{< reuse-image src="img/ui-llm-model-exact.png" srcDark="img/ui-llm-model-exact-dark.png" alt="Панель добавления модели с OpenAI, именем gpt-5.6-luna, переменной OPENAI_API_KEY и Incoming model для исходящей модели" >}}

6. Нажмите **Save model**.
7. Повторите шаги с провайдером **Anthropic**, именем `claude-sonnet-4-5` и переменной `ANTHROPIC_API_KEY`.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/llm/model-patterns/exact-model-name-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/standalone/llm/model-patterns/exact-model-name-config.md" >}}
{{% /version %}}
{{% /conditional-text %}}
{{% conditional-text include-if="kubernetes" %}}
```yaml
apiVersion: agentgateway.dev/v1alpha1
kind: {{< reuse "agw-docs/snippets/agentgatewaymodel.md" >}}
metadata:
  # With no spec.match, clients request the model by this name
  name: gpt-5.6-luna
  namespace: {{< reuse "agw-docs/snippets/namespace.md" >}}
spec:
  parentRefs:
  - group: gateway.networking.k8s.io
    kind: Gateway
    name: agentgateway-proxy
    sectionName: http
  provider: OpenAI
  policies:
    auth:
      secretRef:
        name: openai-secret
```

Задайте `spec.match.model` для имён, недопустимых в `metadata.name` Kubernetes, например с заглавными буквами, `/` или `:`.
{{% /conditional-text %}}

### Префикс без провайдера {#prefix-without-a-provider}

Сопоставляйте семейство моделей, например `gpt-*` или `claude-*`, и передавайте имя без изменений. Поддерживайте одну запись на семейство.

У этого шаблона следующие ограничения.

- Семейство соответствует одному провайдеру. Для предоставления одной модели через Anthropic и Amazon Bedrock используйте [префикс провайдера](#provider-prefix).
- Префикс соответствует только начинающимся с него именам. Например, `gpt-*` не соответствует моделям OpenAI `o3` и `text-embedding-3-small`.

{{% conditional-text include-if="standalone" %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте **LLM** > **Models** и нажмите **Add model**.
2. В списке **Provider** выберите **OpenAI**.
3. Замените **Incoming model match** на `gpt-*`.
4. В **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`.
5. В **Outgoing model** выберите **Incoming model**.
6. Нажмите **Save model**.
7. Повторите шаги с провайдером **Anthropic**, шаблоном `claude-*` и переменной `ANTHROPIC_API_KEY`.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/llm/model-patterns/prefix-without-provider-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/standalone/llm/model-patterns/prefix-without-provider-config.md" >}}
{{% /version %}}
{{% /conditional-text %}}
{{% conditional-text include-if="kubernetes" %}}
```yaml
apiVersion: agentgateway.dev/v1alpha1
kind: {{< reuse "agw-docs/snippets/agentgatewaymodel.md" >}}
metadata:
  name: claude-models
  namespace: {{< reuse "agw-docs/snippets/namespace.md" >}}
spec:
  parentRefs:
  - group: gateway.networking.k8s.io
    kind: Gateway
    name: agentgateway-proxy
    sectionName: http
  match:
    model: "claude-*"
  provider: Anthropic
  policies:
    auth:
      secretRef:
        name: anthropic-secret
```
{{% /conditional-text %}}

### Универсальный шаблон {#catch-all}

Сопоставляйте любое имя через `*` и передавайте его без изменений. Шаблон предоставляет все модели одного провайдера. Неподдерживаемые имена вызывают ошибку у провайдера, а не на шлюзе.

{{% conditional-text include-if="standalone" %}}Шаблон `*` имеет низший приоритет и может служить резервом для имён без совпадений. См. [Объединение шаблонов](#combine-patterns).

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте **LLM** > **Models** и нажмите **Add model**.
2. В списке **Provider** выберите **OpenAI**.
3. Замените **Incoming model match** на `*`.
4. В **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`.
5. В **Outgoing model** убедитесь, что выбрано **Incoming model**.

   {{< reuse-image src="img/ui-llm-model-passthrough.png" srcDark="img/ui-llm-model-passthrough-dark.png" alt="Панель добавления модели с OpenAI, шаблоном *, переменной OPENAI_API_KEY и Incoming model для исходящей модели" >}}

6. Нажмите **Save model**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/llm/model-patterns/catch-all-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/standalone/llm/model-patterns/catch-all-config.md" >}}
{{% /version %}}
{{% /conditional-text %}}
{{% conditional-text include-if="kubernetes" %}}
```yaml
apiVersion: agentgateway.dev/v1alpha1
kind: {{< reuse "agw-docs/snippets/agentgatewaymodel.md" >}}
metadata:
  name: all-openai-models
  namespace: {{< reuse "agw-docs/snippets/namespace.md" >}}
spec:
  parentRefs:
  - group: gateway.networking.k8s.io
    kind: Gateway
    name: agentgateway-proxy
    sectionName: http
  match:
    model: "*"
  provider: OpenAI
  policies:
    auth:
      secretRef:
        name: openai-secret
```

{{< version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
> [!WARNING]
> В версии 1.6 agentgateway не ранжирует модели по специфичности совпадения. Он выбирает первую совпавшую модель в алфавитном порядке `metadata.name`. Универсальная модель может перехватить запросы точного имени или префикса провайдера, и префикс останется в запросе провайдеру. Не привязывайте универсальную модель к одному слушателю с другими.
{{< /version >}}
{{% /conditional-text %}}

### Собственное имя модели {#custom-model-name}

Предоставьте собственное имя, например `fast` или `support-bot`, и сопоставьте его модели провайдера. Изменяйте сопоставление для переключения моделей без обновления клиентов.

{{% conditional-text include-if="standalone" %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте **LLM** > **Models** и нажмите **Add model**.
2. В списке **Provider** выберите **OpenAI**.
3. Замените **Incoming model match** на `fast`.
4. В **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`.
5. В **Outgoing model** выберите **Explicit**. В **Explicit outgoing model** введите или выберите `gpt-5-mini`.

   {{< reuse-image src="img/ui-llm-model-alias.png" srcDark="img/ui-llm-model-alias-dark.png" alt="Панель добавления модели fast с явно заданной исходящей моделью gpt-5-mini" >}}

6. Нажмите **Save model**.
7. Повторите шаги для `support-bot` с провайдером **Anthropic**, переменной `ANTHROPIC_API_KEY` и явно заданной исходящей моделью `claude-haiku-4-5`.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/llm/model-patterns/custom-model-name-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/standalone/llm/model-patterns/custom-model-name-config.md" >}}
{{% /version %}}

Поле `params.model` задаёт модель, получаемую провайдером.
{{% /conditional-text %}}
{{% conditional-text include-if="kubernetes" %}}
```yaml
apiVersion: agentgateway.dev/v1alpha1
kind: {{< reuse "agw-docs/snippets/agentgatewaymodel.md" >}}
metadata:
  name: fast
  namespace: {{< reuse "agw-docs/snippets/namespace.md" >}}
spec:
  parentRefs:
  - group: gateway.networking.k8s.io
    kind: Gateway
    name: agentgateway-proxy
    sectionName: http
  provider: OpenAI
  policies:
    auth:
      secretRef:
        name: openai-secret
    transformations:
    - field: model
      expression: '"gpt-5-mini"'
```

Преобразование `model` задаёт модель, получаемую провайдером.
{{% /conditional-text %}}

Для распределения трафика или переключения между моделями за одним именем используйте {{% conditional-text include-if="standalone" %}}[виртуальную модель]({{< link-hextra path="/documentation/llm/virtual-models/" >}}){{% /conditional-text %}}{{% conditional-text include-if="kubernetes" %}}[виртуальную модель]({{< link-hextra path="/documentation/llm/models/virtual/" >}}){{% /conditional-text %}}.

{{% conditional-text include-if="standalone" %}}
### Объединение шаблонов {#combine-patterns}

Пример предоставляет модели OpenAI и Anthropic с префиксами провайдеров, сопоставляет `support-bot` конкретной модели и использует OpenRouter для имён без совпадений.

```yaml
llm:
  models:
  - name: "openai/*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("openai/")
  - name: "anthropic/*"
    provider: anthropic
    params:
      apiKey: "$ANTHROPIC_API_KEY"
    transformation:
      model: llmRequest.model.stripPrefix("anthropic/")
  - name: support-bot
    provider: anthropic
    params:
      model: claude-haiku-4-5
      apiKey: "$ANTHROPIC_API_KEY"
  - name: "*"
    provider: openrouter
    params:
      apiKey: "$OPENROUTER_API_KEY"
```

При пересечении шаблонов agentgateway выбирает совпадение в следующем порядке.

1. [Виртуальная модель]({{< link-hextra path="/documentation/llm/virtual-models/" >}}) с точным запрошенным именем.
2. Запись с наибольшим числом символов, кроме `*`, независимо от порядка списка. Точные имена предпочтительнее совпадающих шаблонов, а `openai/*` предпочтительнее `*`.
3. Первая запись списка, если число символов, кроме `*`, одинаково. Например, порядок определяет выбор между `claude-*` и `*-latest` для `claude-sonnet-latest`.

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}Веб-интерфейс добавляет модели в конец списка и не умеет менять порядок. Для разрешения равных совпадений добавляйте модели в нужной последовательности.{{< /version >}}

Agentgateway пропускает записи с несовпадающими заголовками `matches` или запрещающими правилами `authorization`. Ошибка возвращается, только если ни одна совпавшая запись не разрешает запрос.

Поэтому более широкий шаблон может обслужить запрос, запрещённый более точным. Применяйте те же правила авторизации к широким совпадениям, включая универсальный шаблон, либо удалите такие записи.
{{% /conditional-text %}}
