---
title: Google Cloud
weight: 20
description: Запустите agentgateway в Google Cloud и обращайтесь к Vertex AI с сервисной учётной записью вместо ключа API.
aliases:
  - ../platforms/gcp/
---

Запустите agentgateway в Cloud Run или GKE и обращайтесь к [Vertex AI]({{< link-hextra path="/integrations/llm/providers/vertex/" >}}) с сервисной учётной записью, которую Google Cloud уже прикрепляет к рабочей нагрузке. Ключ API не попадает в файл конфигурации.

## Аутентификация с сервисной учётной записью {#authenticate-with-a-service-account}

В Cloud Run и GKE Google Cloud предоставляет рабочей нагрузке учётные данные через её сервисную учётную запись. Agentgateway читает их через [Application Default Credentials](https://docs.cloud.google.com/docs/authentication/application-default-credentials) (ADC). ADC используется по умолчанию для провайдера `vertex`, поэтому `auth.gcp` лишь делает этот выбор явным.

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: gemini-2.5-flash
    provider: vertex
    params:
      model: google/gemini-2.5-flash
      vertexProject: my-project-id
      vertexRegion: us-central1
    auth:
      gcp:
        type: accessToken
```

Изучите следующую таблицу, чтобы понять эту конфигурацию.

| Настройка | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления во входящих запросах. |
| `provider` | Провайдер LLM; для Vertex AI задайте `vertex`. |
| `params.model` | Модель Vertex AI, передаваемая вышестоящему сервису; она не обязана совпадать с `name`. |
| `params.vertexProject` | Идентификатор проекта Google Cloud. |
| `params.vertexRegion` | Регион Google Cloud. Если не задан, используется `global`. |
| `auth.gcp.type` | Токен, получаемый через ADC. Для Vertex AI используйте `accessToken`. Используйте `idToken`, если вышестоящий сервис — Cloud Run или другая конечная точка, проверяющая токен удостоверения. |

Полный список настроек Vertex AI см. в разделе [Vertex AI]({{< link-hextra path="/integrations/llm/providers/vertex/" >}}). Для прямого доступа к Gemini API с ключом API см. [Google Gemini]({{< link-hextra path="/integrations/llm/providers/gemini/" >}}).

## Запуск в Cloud Run {#run-on-cloud-run}

Запустите agentgateway как бессерверный контейнер. Cloud Run предоставляет контейнеру удостоверение через сервисную учётную запись и может смонтировать файл конфигурации из Secret Manager.

{{% steps %}}

### Сохраните файл конфигурации как секрет {#store-the-configuration-file-as-a-secret}

```bash
gcloud secrets create agentgateway-config --data-file=config.yaml
```

### Разверните сервис {#deploy-the-service}

```bash
gcloud run deploy agentgateway \
  --image cr.agentgateway.dev/agentgateway:{{< reuse "agw-docs/versions/image-tag.md" >}} \
  --port 4000 \
  --service-account agentgateway@my-project.iam.gserviceaccount.com \
  --set-secrets /config/config.yaml=agentgateway-config:latest \
  --args="-f,/config/config.yaml" \
  --no-allow-unauthenticated
```

{{% /steps %}}

Обратите внимание на следующие сведения.

* **Порт 4000 обслуживает трафик LLM.** Если файл конфигурации не определяет шлюз, неявный шлюз `default` обслуживает трафик LLM на порту `4000`, а трафик MCP — на порту `3000`. Задайте `--port` равным порту для того трафика, который вы маршрутизируете. Подробнее см. [Режимы конфигурации]({{< link-hextra path="/documentation/llm/configuration-modes/" >}}).
* **Сервисная учётная запись служит учётными данными.** Поскольку `auth.gcp` использует ADC, именно `--service-account` позволяет agentgateway вызывать Vertex AI. Ключ API не нужен ни в команде развёртывания, ни в файле конфигурации.
* **Секрет монтируется только для чтения.** Задайте `config.storage.mode` равным `readOnly`, чтобы попытки записи из веб-интерфейса завершались понятным сообщением, а не ошибкой файловой системы. Подробнее см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).

> [!IMPORTANT]
> В примере используется `--no-allow-unauthenticated`. Шлюз с доступом к Vertex AI сам по себе даёт возможность использовать ресурс, поэтому любой, кто может обратиться к нему, может расходовать средства вашего проекта. Если публичный доступ необходим, установите перед ним политику аутентификации. Подробнее см. [Аутентификация и идентификация]({{< link-hextra path="/integrations/auth/" >}}).

## Запуск в GKE {#run-on-gke}

С точки зрения agentgateway GKE — обычный дистрибутив Kubernetes. Доступны два варианта.

* Запустите автономный agentgateway как Deployment с помощью [Helm-чарта]({{< link-hextra path="/documentation/setup/install/helm/" >}}). Свяжите сервисную учётную запись Kubernetes с сервисной учётной записью Google через Workload Identity Federation; та же конфигурация `auth.gcp` будет работать.
* Запустите [управляющий компонент Kubernetes]({{< link-hextra path="/documentation/setup/install/kubernetes/" >}}), который управляет прокси agentgateway с помощью пользовательских ресурсов Kubernetes и Kubernetes Gateway API.

{{< cards >}}
  {{< card link="https://agentgateway.dev/docs/kubernetes/" title="Документация по режиму Kubernetes" icon="external-link" >}}
{{< /cards >}}

## Роли IAM {#iam-roles}

Создайте сервисную учётную запись и предоставьте ей роли, необходимые agentgateway.

```bash
# Create the service account
gcloud iam service-accounts create agentgateway \
  --display-name "agentgateway"

# Grant Vertex AI access
gcloud projects add-iam-policy-binding my-project \
  --member "serviceAccount:agentgateway@my-project.iam.gserviceaccount.com" \
  --role "roles/aiplatform.user"

# Grant access to the configuration secret
gcloud secrets add-iam-policy-binding agentgateway-config \
  --member "serviceAccount:agentgateway@my-project.iam.gserviceaccount.com" \
  --role "roles/secretmanager.secretAccessor"
```

## Сервисы Google Cloud {#google-cloud-services}

| Сервис | Применение |
|-------------|---------|
| [Vertex AI]({{< link-hextra path="/integrations/llm/providers/vertex/" >}}) | Gemini и другие модели, доступные через сервисную учётную запись |
| [Google Gemini]({{< link-hextra path="/integrations/llm/providers/gemini/" >}}) | Прямой доступ к Gemini API с ключом API |
| [Secret Manager](https://cloud.google.com/security/products/secret-manager) | Хранение файла конфигурации и ключей API провайдеров вне Google |
| Cloud Load Balancing | Балансировка нагрузки и завершение TLS перед портом шлюза |
| Cloud Monitoring | Сбор метрик путём опроса [Prometheus]({{< link-hextra path="/documentation/observability/metrics/prometheus/" >}}) |
| Cloud Trace | Сбор трассировок через коллектор [OpenTelemetry]({{< link-hextra path="/documentation/observability/traces/configs/otel/" >}}) |

## Следующие шаги {#next-steps}

* [Vertex AI]({{< link-hextra path="/integrations/llm/providers/vertex/" >}}) — полный справочник провайдера.
* [Настройте веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/" >}}), чтобы обслуживать его на шлюзе.
* [Выберите место хранения конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}) перед монтированием секрета только для чтения.
