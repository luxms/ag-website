---
title: Провайдеры
weight: 10
description: Настройте agentgateway для встроенных провайдеров LLM, провайдеров, совместимых с OpenAI, и моделей в собственной инфраструктуре.
---

Узнайте, как настроить agentgateway для конкретного {{< gloss "Provider" >}}провайдера{{< /gloss >}} LLM.

Об управлении моделями и провайдерами на работающем шлюзе из командной строки см. [Управление ресурсами конфигурации с помощью agctl]({{< link-hextra path="/documentation/operations/config-resources/#agctl" >}}).

## Встроенные провайдеры {#first-class-providers}

Используйте отдельные страницы провайдеров, если agentgateway уже знает базовый URL бэкенда и формат запросов. В список входят Anthropic, OpenAI и многие другие.

## Собственные провайдеры {#custom-providers}

Используйте [собственных провайдеров]({{< link-hextra path="/integrations/llm/providers/custom/" >}}) только для провайдеров без встроенной преднастройки. Например, vLLM, LM Studio или другого сервиса с совместимым [форматом API]({{< link-hextra path="/documentation/llm/api-types/" >}}).

{{< reuse "agw-docs/snippets/model-exposure-patterns-tip.md" >}}

## Аутентификация {#authentication}

В упрощённой конфигурации `llm` аутентификация у провайдера задаётся для каждой модели через `llm.models[]`: обычно `params.apiKey` для ключей API и `auth` для облачных способов. В конфигурации на основе маршрутов используйте `policies.backendAuth` маршрута.

### Ключ API {#api-key}

Задайте ключ API модели через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте **LLM** > **Models** и нажмите **Add model** либо значок **Edit model** существующей модели.
2. В поле **Provider API key** выберите способ передачи ключа.
   * **Env var**: введите имя переменной окружения, например `OPENAI_API_KEY`. Веб-интерфейс сохраняет значение как `$OPENAI_API_KEY`. Переменная должна быть задана при запуске agentgateway.
   * **API key**: введите значение ключа. Веб-интерфейс сохраняет его непосредственно в конфигурации.
   * **File**: введите путь к файлу с ключом.

   {{< reuse-image src="img/ui-llm-add-model.png" srcDark="img/ui-llm-add-model-dark.png" alt="Панель добавления модели с провайдером OpenAI, способом Env var для ключа API и именем переменной OPENAI_API_KEY" >}}

3. Нажмите **Save model**.

Amazon Bedrock и Gemini Enterprise (GCP Vertex) вместо этого показывают способы облачной аутентификации. Для Azure выберите **API key** в поле **Azure credentials**, чтобы увидеть те же варианты. В форме нет поля `auth.key.location`. Для его задания нажмите значок **Raw** (`<>`) в заголовке панели или используйте вкладку **Файл конфигурации**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```
{{% /tab %}}
{{< /tabs >}}

Используйте `auth.key.location`, только если провайдер требует учётные данные не в стандартном месте. Например, Azure часто использует `api-key`:

```yaml
llm:
  models:
  - name: "*"
    provider:
      custom:
        formats:
        - type: completions
    params:
      baseUrl: "https://llm.example.com/v1"
    auth:
      key:
        value: "$API_KEY"
        location:
          header:
            name: api-key
```

### Сквозная передача учётных данных {#credential-passthrough}

Для передачи проверенного входящего JWT провайдеру используйте `passthrough`:

```yaml
llm:
  models:
  - name: "*"
    provider: openAI
    auth:
      passthrough: {}
```

### Аутентификация облачных провайдеров {#cloud-provider-auth}

- **Google Cloud**: `auth.gcp` использует Application Default Credentials (ADC) и может получать access token или ID token в зависимости от выбранного `type`.
- **AWS**: `auth.aws` подписывает запросы бэкенду SigV4 с помощью стандартных учётных данных AWS: переменных окружения, профиля экземпляра или общего профиля конфигурации.
- **Azure**: `auth.azure` использует Entra ID. `auth.azure.implicit` автоматически находит учётные данные через `DefaultAzureCredential` Azure SDK.

Это стандартные механизмы аутентификации соответствующих встроенных провайдеров. Переопределять их обычно требуется только для собственной обработки учётных данных.

Пример явно задаёт аутентификацию для каждого облачного провайдера. Он использует [префиксы провайдеров]({{< link-hextra path="/documentation/llm/about/#provider-prefix" >}}), например `bedrock/*`, для направления запросов соответствующему провайдеру.

```yaml
llm:
  models:
  - name: "vertex/*"
    provider: vertex
    params:
      vertexProject: my-project-id
      vertexRegion: us-central1
    auth:
      gcp:
        type: accessToken
    transformation:
      model: llmRequest.model.stripPrefix("vertex/")
  - name: "bedrock/*"
    provider: bedrock
    params:
      awsRegion: us-west-2
    auth:
      aws: {}
    transformation:
      model: llmRequest.model.stripPrefix("bedrock/")
  - name: "azure/*"
    provider: azure
    params:
      azureResourceName: my-resource-name
      azureResourceType: openAI
    auth:
      azure:
        implicit: {}
    transformation:
      model: llmRequest.model.stripPrefix("azure/")
```

## TLS для подключения к провайдеру {#upstream-tls}

Agentgateway использует TLS с настройками по умолчанию, если модель использует встроенного провайдера или `baseUrl`, начинающийся с `https://`. Чтобы изменить настройки, например добавить доверенный частный центр сертификации или предъявить клиентский сертификат, задайте TLS в `llm.models[].tls`.

Если несколько моделей ссылаются на одного именованного провайдера, задайте `tls` один раз в `llm.providers[].defaults.tls`. Каждая модель, которая ссылается на провайдера, использует эти настройки, если у неё нет собственного `tls`. Настройки модели полностью заменяют настройки провайдера и не объединяются с ними. Повторите все поля, необходимые модели.

В следующем примере настраивается самостоятельно развёрнутый провайдер с частным центром сертификации. Обе модели используют настройки TLS провайдера и отправляют ему разные имена моделей.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  providers:
  - name: local
    provider:
      custom:
        formats:
        - type: completions
    params:
      baseUrl: https://llm.example.test/v1
    defaults:
      tls:
        root: /certs/trusted.crt
  models:
  - name: local/small
    provider:
      reference: local
    params:
      model: small
  - name: local/large
    provider:
      reference: local
    params:
      model: large
```

| Поле | Описание |
| ----- | ----------- |
| `llm.providers[].defaults.tls` | Настройки TLS для каждой модели, ссылающейся на этого провайдера. Принимает те же поля, что и `llm.models[].tls`. |
| `tls.root` | Путь к файлу PEM с доверенными сертификатами центров сертификации. Если agentgateway не может прочитать файл, загрузка конфигурации завершается ошибкой. При запуске agentgateway в контейнере подключите файл к контейнеру. |
| `tls.hostname` | Имя сервера для SNI и проверки сертификата. |
| `tls.subjectAltNames` | Дополнительные альтернативные имена субъекта, принимаемые в сертификате провайдера. |
| `tls.cert`, `tls.key` | Пути к клиентскому сертификату и закрытому ключу для взаимной аутентификации TLS. |
| `llm.models[].params.model` | Имя модели, которое agentgateway отправляет провайдеру. Для модели со ссылкой на провайдера можно задать только этот параметр. |

Все настройки TLS описаны в разделе [«TLS на бэкенде»]({{< link-hextra path="/documentation/configuration/security/backend-tls/" >}}).
