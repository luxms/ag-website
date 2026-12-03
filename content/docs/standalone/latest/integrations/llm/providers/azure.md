---
title: Azure
weight: 15
icon: /integrations/providers/bw/azure.svg
description: Направляйте LLM-трафик agentgateway к моделям в Microsoft Azure AI.
---

Настройте Microsoft Azure AI как провайдера LLM в agentgateway.

## Аутентификация {#authentication}

Прежде чем использовать Azure как провайдера LLM, необходимо пройти аутентификацию одним из стандартных [способов аутентификации Azure](https://learn.microsoft.com/en-us/azure/ai-services/authentication). В автономном режиме (standalone) аутентификация настраивается полями `llm.models[]` (например, `params.apiKey` или `auth.azure`). В конфигурациях на основе маршрутов используйте `policies.backendAuth.azure`.

> [!IMPORTANT]
> Для аутентификации через Azure CLI требуется установить `az` или `azd` и выполнить вход. Agentgateway вызывает CLI, когда ему нужен токен. Он не запускает интерактивную процедуру и не выполняет за вас `az login` или `azd auth login`. Ни одна из этих команд не входит в комплект agentgateway. Монтирование каталога учётных данных, например `~/.azure`, делает кешированное состояние входа доступным внутри контейнера, но не устанавливает CLI. Используйте аутентификацию через Azure CLI только при запуске agentgateway непосредственно на локальном компьютере. Если agentgateway работает в контейнере, используйте ключ API, секрет клиента, управляемую идентичность или идентичность рабочей нагрузки.

### Используйте роль с минимальными привилегиями для Azure AI Foundry {#foundry-least-privilege-role}

{{< reuse "agw-docs/snippets/azure-foundry-least-privilege-role.md" >}}

## Конфигурация {#configuration}

Azure поддерживает два типа конечных точек:

- **Azure AI Foundry** (`foundry`): Подключение к конечным точкам проектов Azure AI Foundry по адресу `{resourceName}.services.ai.azure.com`.
- **Azure OpenAI** (`openAI`): прямое подключение к развёртываниям Azure OpenAI Service по адресу `{resourceName}.openai.azure.com`.

Модель можно добавить в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают те же модели, что и на вкладке **Файл конфигурации**.

1. Необязательно: для аутентификации с ключом API задайте ключ в переменной окружения `AZURE_API_KEY`. При сохранении модели веб-интерфейс проверяет, что переменная существует.

   ```sh
   export AZURE_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В раскрывающемся списке **Provider** выберите **Azure**.
5. В поле **Incoming model match** замените значение по умолчанию `azure/*` именем модели для сопоставления, например `*` или `gpt-4.1`.
6. В разделе **Azure credentials** выберите один из следующих вариантов.
   * **Default**: неявная аутентификация Entra ID.
   * **Managed**: управляемая идентичность. При необходимости введите идентификатор клиента назначаемой пользователем идентичности.
   * **API key**: выберите **Env var** и введите `AZURE_API_KEY`.
7. Введите **Azure resource name**, например `your-resource-name`.
8. В поле **Azure resource type** выберите **Foundry** или **OpenAI**. Для **Foundry** можно также указать **Azure project name**, например `your-project-name`. Если оставить поле пустым, agentgateway использует имя ресурса.
9. Необязательно: укажите **Azure API version**. Чтобы использовать значение по умолчанию, оставьте поле пустым.

   {{< reuse-image src="img/ui-llm-add-model-azure-foundry.png" srcDark="img/ui-llm-add-model-azure-foundry-dark.png" alt="Панель Add model: провайдер Azure, учётные данные Default, имя ресурса Azure your-resource-name, тип ресурса Foundry и имя проекта Azure your-project-name" >}}

10. Нажмите **Save model**.

Вариант **API key** сохраняет ключ в `params.apiKey`. Пример **Foundry (ключ API)** на вкладке **Файл конфигурации** вместо этого использует блок `auth.key`, который отправляет ключ в заголовке `api-key`. Чтобы записать этот блок, нажмите значок **Raw** (`<>`) в заголовке панели или воспользуйтесь вкладкой **Файл конфигурации**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/snippets/review-configuration.md" >}}

{{< tabs >}}

{{% tab name="Foundry (неявная аутентификация)" %}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: azure
    params:
      azureResourceName: "your-resource-name"
      azureResourceType: foundry
      azureProjectName: "your-project-name"
```

{{% /tab %}}
{{% tab name="Foundry (ключ API)" %}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "gpt-4.1"
    provider: azure
    auth:
      key:
        value: "$AZURE_API_KEY"
        location:
          header:
            name: api-key
    params:
      azureResourceName: "your-resource-name"
      azureResourceType: foundry
      azureProjectName: "your-project-name"
```

{{% /tab %}}
{{% tab name="Azure OpenAI (неявная аутентификация)" %}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "gpt-4.1"
    provider: azure
    params:
      azureResourceName: "your-resource-name"
      azureResourceType: openAI
```

{{% /tab %}}
{{< /tabs >}}

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

| Параметр | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления во входящих запросах. Когда клиент отправляет `"model": "<name>"`, запрос направляется этому провайдеру. Используйте `*` для сопоставления с любым именем модели. |
| `provider` | Провайдер LLM; для моделей Azure AI задайте `azure`. |
| `params.azureResourceName` | Имя ресурса Azure, используемое для построения имени хоста конечной точки. |
| `params.azureResourceType` | Тип конечной точки: `foundry` для Azure AI Foundry или `openAI` для Azure OpenAI Service. |
| `params.azureProjectName` | Имя проекта Foundry. Необязательно. Если не задано, по умолчанию используется `azureResourceName`. |
| `params.azureApiVersion` | Необязательное переопределение версии API. По умолчанию — `v1`. Для устаревших развёртываний используйте версию с датой, например `2024-04-01-preview`. |
| `params.model` | Конкретная модель Azure. Если задана, используется для всех запросов. Если не задана, запрос должен содержать модель для использования. |
| `params.apiKey` | Ключ API Azure для аутентификации. Если не задан, используется неявная аутентификация Entra ID. На переменные окружения можно ссылаться с помощью синтаксиса `$VAR_NAME`. |
{{% /tab %}}
{{< /tabs >}}

## Расширенная конфигурация {#advanced-configuration}

Для сложных сценариев Azure AI используйте традиционный формат конфигурации с прослушивателями и маршрутами. На следующих вкладках показаны примеры для разных способов аутентификации.

{{< tabs >}}

{{% tab name="Foundry (неявная аутентификация)" %}}
**Azure AI Foundry с неявной аутентификацией**: используйте `DefaultAzureCredential` для автоматического обнаружения учётных данных в окружении (Azure CLI, управляемая идентичность, идентичность рабочей нагрузки или переменные окружения).

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- matches:
  - path:
      pathPrefix: /azure
  backends:
  - ai:
      name: azure
      provider:
        azure:
          resourceName: "your-resource-name"
          projectName: "your-project-name"
          resourceType: foundry
          model: gpt-4.1
```

{{< reuse "agw-docs/snippets/review-configuration.md" >}}
{{< reuse-append "agw-docs/snippets/provider-azure-base-configuration.md" >}}
| `backendAuth.azure.implicit` | Неявная аутентификация через `DefaultAzureCredential`, который автоматически обнаруживает учётные данные в окружении. |
{{< /reuse-append >}}

{{% /tab %}}
{{% tab name="Foundry (секрет клиента)" %}}
**Azure AI Foundry с секретом клиента**: используйте учётные данные субъекта-службы Azure для аутентификации agentgateway на конечной точке Azure AI Foundry.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- matches:
  - path:
      pathPrefix: /azure
  policies:
    backendAuth:
      azure:
        explicitConfig:
          clientSecret:
            tenant_id: "<your-tenant-id>"
            client_id: "<your-client-id>"
            client_secret: "<your-client-secret>"
  backends:
  - ai:
      name: azure
      provider:
        azure:
          resourceName: "your-resource-name"
          projectName: "your-project-name"
          resourceType: foundry
          model: gpt-4.1
```

{{< reuse "agw-docs/snippets/review-configuration.md" >}}
{{< reuse-append "agw-docs/snippets/provider-azure-base-configuration.md" >}}
| `backendAuth.azure.explicitConfig.clientSecret` | Аутентификация субъекта-службы Azure с идентификатором арендатора, идентификатором клиента и секретом клиента. |
{{< /reuse-append >}}

{{% /tab %}}
{{% tab name="Секрет клиента" %}}
**Аутентификация с секретом клиента**
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - ai:
      name: azure
      provider:
        azure:
          resourceName: "your-resource-name"
          resourceType: openAI
          model: gpt-4.1
  policies:
    backendAuth:
      azure:
        explicitConfig:
          clientSecret:
            tenant_id: "<your-tenant-id>"
            client_id: "<your-client-id>"
            client_secret: "<your-client-secret>"
```

{{< reuse "agw-docs/snippets/review-configuration.md" >}}
{{< reuse-append "agw-docs/snippets/provider-azure-base-configuration.md" >}}
| `backendAuth.azure.explicitConfig.clientSecret` | Аутентификация субъекта-службы Azure с идентификатором арендатора, идентификатором клиента и секретом клиента. |
{{< /reuse-append >}}

{{% /tab %}}
{{% tab name="Идентичность, назначаемая системой" %}}
**Управляемая идентичность, назначаемая системой**: служба Azure Instance Metadata Service автоматически выдаёт agentgateway токен доступа для вызова служб Azure AI.

Для использования управляемой идентичности, назначаемой системой:
* Agentgateway должен работать на ресурсе Azure, например виртуальной машине или экземпляре контейнера.
* Для ресурса Azure должна быть включена управляемая идентичность.
* Идентичность ресурса Azure должна иметь права и сетевую возможность доступа к службам Azure AI.

Оставьте `managedIdentity` пустым, чтобы использовать идентичность ресурса Azure, на котором работает agentgateway.
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - ai:
      name: azure
      provider:
        azure:
          resourceName: "your-resource-name"
          resourceType: openAI
          model: gpt-4.1
  policies:
    backendAuth:
      azure:
        explicitConfig:
          managedIdentity: {}
```

{{< reuse "agw-docs/snippets/review-configuration.md" >}}
{{< reuse-append "agw-docs/snippets/provider-azure-base-configuration.md" >}}
| `backendAuth.azure.explicitConfig.managedIdentity` | Использование управляемой идентичности Azure. Оставьте объект пустым для использования идентичности, назначаемой системой. |
{{< /reuse-append >}}

{{% /tab %}}
{{% tab name="Идентичность, назначаемая пользователем" %}}
**Управляемая идентичность, назначаемая пользователем**: вручную назначьте управляемую идентичность, которую agentgateway будет использовать для вызова служб Azure AI. В отличие от идентичности, назначаемой системой, её жизненным циклом управляете вы. Поэтому она не привязана к базовому ресурсу Azure и может совместно использоваться другими ресурсами Azure.

Для использования управляемой идентичности, назначаемой пользователем:
* Agentgateway должен работать на ресурсе Azure, например виртуальной машине или экземпляре контейнера.
* Создайте идентичность, назначаемую пользователем, и присоедините её к ресурсу Azure.
* Выбранная идентичность должна иметь права и сетевую возможность доступа к службам Azure AI.

Укажите идентификатор клиента используемой управляемой идентичности, назначаемой пользователем. Вместо него можно также указать идентификатор объекта или ресурса.
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - ai:
      name: azure
      provider:
        azure:
          resourceName: "your-resource-name"
          resourceType: openAI
          model: gpt-4.1
  policies:
    backendAuth:
      azure:
        explicitConfig:
          managedIdentity:
            userAssignedIdentity:
              clientId: "<your-managed-identity-client-id>"
              # OR use objectId or resourceId instead
              # objectId: "your-managed-identity-object-id"
              # resourceId: "/subscriptions/.../resourceGroups/.../providers/Microsoft.ManagedIdentity/userAssignedIdentities/..."
```

{{< reuse "agw-docs/snippets/review-configuration.md" >}}
{{< reuse-append "agw-docs/snippets/provider-azure-base-configuration.md" >}}
| `backendAuth.azure.explicitConfig.managedIdentity.userAssignedIdentity` | Использование управляемой идентичности, назначаемой пользователем. Укажите ровно одно из полей: `clientId`, `objectId` или `resourceId`. |
{{< /reuse-append >}}

{{% /tab %}}
{{% tab name="Идентичность рабочей нагрузки" %}}
**Идентичность рабочей нагрузки**: аутентификация из Kubernetes без хранения учётных данных Azure в кластере.

Для использования идентичности рабочей нагрузки:
* Agentgateway должен работать в кластере Kubernetes.
* Кластер должен использовать федеративный OIDC для аутентификации.
* Федеративная идентичность должна связывать учётную запись службы Kubernetes с идентичностью Azure, имеющей доступ к службам Azure AI.

В AKS выполните следующие действия для подготовки кластера.

1. [Включите Microsoft Entra Workload ID в кластере](https://learn.microsoft.com/azure/aks/workload-identity-deploy-cluster).

2. Создайте назначаемую пользователем управляемую идентичность. Затем назначьте ей роль для ресурса Azure AI. Для Azure AI Foundry подходит встроенная роль `Foundry User`, но она разрешает все действия с данными ресурса. Чтобы разрешить только запросы инференса, отправляемые шлюзом, используйте пользовательскую роль. Подробнее см. [роль с минимальными привилегиями для Azure AI Foundry](#foundry-least-privilege-role).

3. Создайте федеративные учётные данные, доверяющие учётной записи службы, которую использует agentgateway. По умолчанию Helm-чарт для автономного режима называет учётную запись службы по имени релиза Helm. Для релиза `agentgateway` в пространстве имён `agentgateway` используйте следующий субъект. Субъект должен точно соответствовать пространству имён и имени учётной записи службы.

   ```txt
   system:serviceaccount:agentgateway:agentgateway
   ```

4. Настройте Helm-чарт так, чтобы он добавлял аннотацию к этой учётной записи службы и метку к поду для вебхука идентичности рабочей нагрузки Azure.

   ```yaml
   serviceAccount:
     create: true
     annotations:
       azure.workload.identity/client-id: <managed-identity-client-id>

   podLabels:
     azure.workload.identity/use: "true"
   ```

Затем выберите идентичность рабочей нагрузки в конфигурации agentgateway.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - ai:
      name: azure
      provider:
        azure:
          resourceName: "your-resource-name"
          resourceType: openAI
          model: gpt-4.1
  policies:
    backendAuth:
      azure:
        explicitConfig:
          workloadIdentity: {}
    backendTLS: {}
```

{{< reuse "agw-docs/snippets/review-configuration.md" >}}
{{< reuse-append "agw-docs/snippets/provider-azure-base-configuration.md" >}}
| `backendAuth.azure.explicitConfig.workloadIdentity` | Использование идентичности рабочей нагрузки Azure в средах Kubernetes. |
{{< /reuse-append >}}

{{% /tab %}}
{{< /tabs >}}

## Использование моделей Claude в Azure AI Foundry {#use-claude-models-on-azure-ai-foundry}

[Azure AI Foundry](https://ai.azure.com/) размещает модели Anthropic Claude на нативных конечных точках Anthropic. Если задать `azureResourceType: foundry` и имя модели, начинающееся с `claude-`, agentgateway автоматически направляет запросы по нативному пути Anthropic (`/anthropic/v1/messages`) вместо пути, совместимого с OpenAI, и добавляет обязательный заголовок `anthropic-version`. Помимо указания имени модели Claude дополнительная конфигурация не требуется.

> [!NOTE]
> Подробнее о моделях Claude в Azure AI Foundry см. [документацию Microsoft](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude).

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- name: azure
  matches:
  - path:
      pathPrefix: /azure-anthropic #prefix example
  backends:
  - ai:
      name: azure
      provider:
        azure:
          resourceName: your-foundry-resource
          projectName: your-project-name
          resourceType: foundry
          model: claude-sonnet-4-6
    policies:
      backendAuth:
        key:
          value: your-api-key
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
|---------|-------------|
| `ai.name` | Имя бэкенда ИИ. |
| `ai.provider.azure.resourceName` | Имя ресурса Azure AI Foundry, используемое для формирования имени хоста конечной точки. |
| `ai.provider.azure.projectName` | Имя проекта Foundry. Необязательно. Если не задано, по умолчанию используется `resourceName`. |
| `ai.provider.azure.resourceType` | Задайте `foundry`, чтобы использовать конечные точки Azure AI Foundry. |
| `ai.provider.azure.model` | Развёртывание модели Claude, которому отправляются запросы, например `claude-sonnet-4-6`. |
| `policies.backendAuth.key.value` | API-ключ Azure AI Foundry. Можно ссылаться на переменные окружения с помощью синтаксиса `$VAR_NAME`. Ключ автоматически отправляется в заголовке `Authorization`. Другие способы аутентификации описаны в разделе [аутентификация бэкенда]({{< link-hextra path="/documentation/configuration/security/backend-authn/" >}}). |

Запустив agentgateway с этой конфигурацией, отправьте запрос для проверки:

```sh
curl -X POST http://localhost:4000/azure-anthropic \
  -H "Content-Type: application/json" \
  -d '{
    "max_tokens": 256,
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

<span id="use-microsoft-decision-models-on-azure-ai-foundry"></span>

## Использование Decisions в Azure {#use-decisions-on-azure}

Модели Azure могут отвечать на вопросы классификации входных данных, например какой из нескольких вариантов подходит лучше всего или насколько вероятно, что утверждение истинно. {{< reuse "agw-docs/snippets/agentgateway.md" >}} принимает два формата клиентских запросов к этим моделям:

- **Decisions API** (`/v1/decisions`): Формат, совместимый с OpenAI, с типами вопросов `predicate`, `choice` и `score`. Ещё один пример этого API приведён в [руководстве по защитным проверкам Jev]({{< link-hextra path="/integrations/llm/guardrails/jev/" >}}).
- **SystemOne** (`/v1/systemone`): Формат TypeSafe с соответствующими типами вопросов `noul`, `choice` и `score`.

Выберите конечную точку Azure, на которой размещена модель. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} преобразует запросы и ответы в нативный формат конечной точки бэкенда.

- **Azure OpenAI**: Разверните модель, поддерживающую [Azure OpenAI Decisions API](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/decisions), например `gpt-6-luna`. Azure OpenAI принимает оба клиентских формата по пути `/openai/v1/decisions`: запросы Decisions отправляются без изменений, а запросы SystemOne преобразуются в Decisions.
- **Azure AI Foundry**: Разверните Microsoft-Decision-1 в ресурсе Foundry. Foundry принимает оба клиентских формата по адресу `https://{resourceName}.cognitiveservices.azure.com/providers/microsoft/v1/systemone`: запросы SystemOne отправляются без изменений, а запросы Decisions преобразуются в SystemOne.

Перед началом войдите через Azure CLI или Azure Developer CLI под идентичностью, имеющей доступ к инференсу на ресурсе.

1. Сохраните следующую конфигурацию в `config-decisions.yaml`. Выберите вкладку конечной точки, на которой размещена модель, и замените имена ресурса и развёртывания своими значениями.

   {{< reuse "agw-docs/snippets/review-configuration.md" >}}

   {{< tabs >}}
   {{% tab name="Azure OpenAI" %}}
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - auth:
         azure:
           developerImplicit: {}
       name: azure-decisions
       params:
         azureResourceName: my-openai-resource
         azureResourceType: openAI
         model: my-decision-deployment
       provider: azure
     port: 3000
   ```
   {{% /tab %}}
   {{% tab name="Azure AI Foundry" %}}
   ```yaml
   # yaml-language-server: $schema=https://agentgateway.dev/schema/config
   llm:
     models:
     - auth:
         azure:
           developerImplicit: {}
       name: azure-decisions
       params:
         azureResourceName: my-foundry-resource
         azureResourceType: foundry
         model: my-decision-deployment
       provider: azure
     port: 3000
   ```
   {{% /tab %}}
   {{< /tabs >}}

   {{< reuse "agw-docs/snippets/review-table.md" >}}

   | Параметр | Описание |
   |---------|-------------|
   | `name` | Имя модели, которое клиенты отправляют в поле `model`. Это не имя развёртывания Azure. Запрос с любым другим именем модели возвращает ошибку `404`. |
   | `provider` | Задайте `azure` для Azure. |
   | `auth.azure.developerImplicit` | Аутентификация с учётными данными, полученными при входе через Azure CLI или Azure Developer CLI. |
   | `params.azureResourceName` | Имя ресурса Azure, используемое для формирования имени хоста конечной точки. |
   | `params.azureResourceType` | Задайте `openAI` для Azure OpenAI или `foundry` для Azure AI Foundry. |
   | `params.model` | Имя развёртывания Azure. {{< reuse "agw-docs/snippets/agentgateway.md" >}} отправляет это имя бэкенду, заменяя значение `model` в клиентском запросе. |

   Оба пути запросов обслуживаются одной моделью. Настраивать маршрут для каждого пути не требуется.

2. Проверьте конфигурацию, затем запустите agentgateway.

   ```sh
   agentgateway --validate-only -f config-decisions.yaml
   agentgateway -f config-decisions.yaml
   ```

3. В другом терминале отправьте вопрос типа predicate через Decisions API.

   ```sh
   curl --fail-with-body --max-time 120 http://localhost:3000/v1/decisions \
     -H 'Content-Type: application/json' \
     -d '{
       "input": "I was charged twice. Can I get a refund?",
       "model": "azure-decisions",
       "questions": [{
         "instructions": "Is the customer asking for a refund?",
         "name": "refund_requested",
         "type": "predicate"
       }]
     }'
   ```

   Ответ содержит вероятность того, что клиент запросил возврат средств, и данные об использовании токенов запросом. Подробнее о формате запроса см. [Decisions]({{< link-hextra path="/documentation/llm/api-types/decisions/" >}}).

4. Отправьте тот же вопрос в клиентском формате SystemOne. SystemOne принимает входные данные в `state`, вопросы — как карту с именами в качестве ключей, и возвращает карту `answers`.

   ```sh
   curl --fail-with-body --max-time 120 http://localhost:3000/v1/systemone \
     -H 'Content-Type: application/json' \
     -d '{
       "model": "azure-decisions",
       "questions": {
         "refund_requested": {
           "instructions": "Is the customer asking for a refund?",
           "type": "noul"
         }
       },
       "state": "I was charged twice. Can I get a refund?"
     }'
   ```

   > [!NOTE]
   > Защитные проверки промптов отключены для запросов в формате SystemOne.

5. По завершении остановите agentgateway сочетанием Ctrl+C.
