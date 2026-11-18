---
title: Azure
weight: 30
description: Запустите agentgateway в Azure и обращайтесь к Azure OpenAI с управляемым удостоверением вместо ключа API.
aliases:
  - ../platforms/azure/
---

Запустите agentgateway в Azure Container Apps или AKS и обращайтесь к [Azure OpenAI]({{< link-hextra path="/integrations/llm/providers/azure/" >}}) с управляемым удостоверением, которое Azure уже прикрепляет к рабочей нагрузке. Ключ API не попадает в файл конфигурации.

## Аутентификация с управляемым удостоверением {#authenticate-with-a-managed-identity}

Azure предоставляет контейнеру учётные данные через управляемое удостоверение в Container Apps и через удостоверение рабочей нагрузки в AKS. Agentgateway получает токен Entra ID с помощью доступного механизма.

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

{{< tabs >}}

{{% tab name="Автоматическое определение" %}}

Используйте `auth.azure.implicit` для определения метода по среде. Agentgateway использует удостоверение рабочей нагрузки в Kubernetes, управляемое удостоверение в вычислительных сервисах Azure и локальные инструменты разработчика на рабочей станции.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: "*"
    provider: azure
    params:
      model: gpt-4o
      azureResourceName: my-resource
      azureResourceType: openAI
    auth:
      azure:
        implicit: {}
```

{{% /tab %}}

{{% tab name="Назначенное пользователем удостоверение" %}}

Если к контейнеру прикреплено несколько удостоверений, укажите нужное по идентификатору клиента. Вместо `clientId` допускаются `objectId` и `resourceId`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: "*"
    provider: azure
    params:
      model: gpt-4o
      azureResourceName: my-resource
      azureResourceType: openAI
    auth:
      azure:
        explicitConfig:
          managedIdentity:
            userAssignedIdentity:
              clientId: 00000000-0000-0000-0000-000000000000
```

{{% /tab %}}

{{< /tabs >}}

Изучите следующую таблицу, чтобы понять эту конфигурацию.

| Настройка | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления во входящих запросах. Используйте `*` для сопоставления с любым именем модели. |
| `provider` | Провайдер LLM; для Azure AI задайте `azure`. |
| `params.model` | Имя развёртывания, передаваемое вышестоящему сервису. |
| `params.azureResourceName` | Имя ресурса Azure. |
| `params.azureResourceType` | Тип конечной точки: `openAI` для Azure OpenAI Service или `foundry` для проекта Azure AI Foundry. |
| `auth.azure` | Аутентификация Entra ID. Используйте `implicit` для определения метода по среде или `explicitConfig` для указания секрета клиента, управляемого удостоверения или удостоверения рабочей нагрузки. |

Конфигурации с секретом клиента и удостоверением рабочей нагрузки, а также тип конечной точки Azure AI Foundry описаны в разделе [Azure]({{< link-hextra path="/integrations/llm/providers/azure/" >}}).

> [!IMPORTANT]
> Аутентификация Azure CLI удобна при разработке, но не предназначена для развёртывания. Когда agentgateway нужен токен, он вызывает `az` или `azd`, а ни одной из этих команд в образе контейнера нет. В контейнере используйте управляемое удостоверение, удостоверение рабочей нагрузки или секрет клиента.

## Запуск в Azure Container Apps {#run-on-azure-container-apps}

Запустите agentgateway как бессерверный контейнер с назначенным пользователем удостоверением.

```bash
az containerapp create \
  --name agentgateway \
  --resource-group my-rg \
  --environment my-env \
  --image cr.agentgateway.dev/agentgateway:{{< reuse "agw-docs/versions/image-tag.md" >}} \
  --target-port 4000 \
  --ingress internal \
  --user-assigned /subscriptions/<sub-id>/resourceGroups/my-rg/providers/Microsoft.ManagedIdentity/userAssignedIdentities/agentgateway-identity
```

Обратите внимание на следующие сведения.

* **Порт 4000 обслуживает трафик LLM.** Если файл конфигурации не определяет шлюз, неявный шлюз `default` обслуживает трафик LLM на порту `4000`, а трафик MCP — на порту `3000`. Задайте `--target-port` равным порту для того трафика, который вы маршрутизируете. Подробнее см. [Режимы конфигурации]({{< link-hextra path="/documentation/llm/configuration-modes/" >}}).
* **Удостоверение служит учётными данными.** Поскольку `auth.azure` использует удостоверение, прикреплённое к контейнеру, именно `--user-assigned` позволяет agentgateway вызывать Azure OpenAI. Ключ API не нужен ни в команде создания, ни в файле конфигурации.
* **Контейнеру по-прежнему нужен файл конфигурации.** Команда выше запускает образ без флага `-f`, поэтому agentgateway генерирует стандартную конфигурацию, которая не маршрутизирует запросы в Azure. Смонтируйте свой файл с помощью тома Azure Files или встроите его в свой образ и передайте через `-f`. Подробнее см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).
* **`--ingress internal` оставляет шлюз внутри среды.** Шлюз с доступом к Azure OpenAI сам по себе даёт возможность использовать ресурс, поэтому любой, кто может обратиться к нему, может расходовать средства вашего ресурса. Перед переходом на `--ingress external` установите перед ним политику аутентификации. Подробнее см. [Аутентификация и идентификация]({{< link-hextra path="/integrations/auth/" >}}).

## Запуск в AKS {#run-on-aks}

С точки зрения agentgateway AKS — обычный дистрибутив Kubernetes. Доступны два варианта.

* Запустите автономный agentgateway как Deployment с помощью [Helm-чарта]({{< link-hextra path="/documentation/setup/install/helm/" >}}). Включите дополнение удостоверений рабочих нагрузок и добавьте аннотацию сервисной учётной записи пода; `auth.azure.implicit` автоматически подхватит удостоверение рабочей нагрузки.
* Запустите [управляющий компонент Kubernetes]({{< link-hextra path="/documentation/setup/install/kubernetes/" >}}), который управляет прокси agentgateway с помощью пользовательских ресурсов Kubernetes и Kubernetes Gateway API.

{{< cards >}}
  {{< card link="https://agentgateway.dev/docs/kubernetes/" title="Документация по режиму Kubernetes" icon="external-link" >}}
{{< /cards >}}

## Назначение ролей {#role-assignments}

Назначьте управляемому удостоверению роли, необходимые agentgateway.

```bash
# Get the managed identity principal ID
PRINCIPAL_ID=$(az identity show --name agentgateway-identity \
  --resource-group my-rg --query principalId -o tsv)

# Grant Azure OpenAI access
az role assignment create \
  --assignee $PRINCIPAL_ID \
  --role "Cognitive Services OpenAI User" \
  --scope /subscriptions/<sub-id>/resourceGroups/my-rg/providers/Microsoft.CognitiveServices/accounts/my-openai

# Grant Key Vault access, if you store the API keys of other providers there
az role assignment create \
  --assignee $PRINCIPAL_ID \
  --role "Key Vault Secrets User" \
  --scope /subscriptions/<sub-id>/resourceGroups/my-rg/providers/Microsoft.KeyVault/vaults/my-vault
```

## Сервисы Azure {#azure-services}

| Сервис | Применение |
|-------------|---------|
| [Azure OpenAI]({{< link-hextra path="/integrations/llm/providers/azure/" >}}) | GPT и другие модели, доступные через управляемое удостоверение |
| [Azure Content Safety]({{< link-hextra path="/documentation/llm/prompt-guards/azure-content-safety/" >}}) | Модерация промптов и ответов |
| [Azure Key Vault](https://azure.microsoft.com/en-us/products/key-vault/) | Хранение ключей API провайдеров вне Azure |
| Azure Application Gateway | Балансировка нагрузки, завершение TLS и WAF перед портом шлюза |
| Azure Monitor | Сбор метрик и журналов |
| Application Insights | Сбор трассировок через коллектор [OpenTelemetry]({{< link-hextra path="/documentation/observability/traces/configs/otel/" >}}) |

## Следующие шаги {#next-steps}

* [Azure]({{< link-hextra path="/integrations/llm/providers/azure/" >}}) — полный справочник провайдера, включая Azure AI Foundry.
* [Настройте веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/" >}}), чтобы обслуживать его на шлюзе.
* [Выберите место хранения конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}) перед монтированием файла только для чтения.
