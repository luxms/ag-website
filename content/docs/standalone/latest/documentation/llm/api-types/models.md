---
title: Модели
weight: 55
description: Получайте список доступных моделей через agentgateway с помощью Models API, совместимого с OpenAI.
---

Models API (`/v1/models`) возвращает список моделей, которые клиенты могут запрашивать через agentgateway. Клиенты также могут использовать `/models` без префикса `/v1`.

## Об API {#about}

Agentgateway поддерживает Models API, совместимый с OpenAI. Используйте эту конечную точку, когда клиентам нужно узнать доступные идентификаторы моделей: например, веб-интерфейсам, SDK или инструментам разработчика, заполняющим переключатели моделей из `/v1/models`.

Каждая модель в списке содержит поля объекта модели OpenAI `id`, `object`, `created` и `owned_by`. Если в каталоге есть метаданные модели, запись также включает следующие поля, а `created` получает дату выпуска модели из каталога. Поля без данных в каталоге опускаются.

- `name`: Отображаемое имя.
- `context_window`, `context_length`, `max_input_tokens`, and `max_tokens`: Лимиты токенов.
- `architecture.input_modalities` and `architecture.output_modalities`: Поддерживаемые типы входных и выходных данных, например `text`, `image` и `file`.
- `capabilities`: Поддержка моделью `reasoning`, `structured_outputs`, `tools` и `temperature`.
- `supported_parameters`: Допустимые параметры запроса, определяемые лимитами и возможностями модели.

## Настройка типа маршрута {#route-type-configuration}

В упрощённой конфигурации `llm` agentgateway автоматически назначает запросам `/v1/models` тип маршрута `models`, поэтому явно настраивать маршрут не требуется.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```

> [!NOTE]
> Подробнее о маршрутизации моделей и режимах конфигурации см. [Маршрутизация моделей и псевдонимы]({{< link-hextra path="/documentation/llm/about/" >}}).

## Раскрытие шаблонов {#wildcard-expansion}

Имена с шаблонами в `llm.models`, например `*` или `openai/*`, раскрываются в соответствующие идентификаторы моделей в ответе `/v1/models`. Agentgateway получает эти идентификаторы из [каталога моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/#configure-a-model-catalog" >}}) для соответствующего провайдера. Каталог объединяет встроенные данные со всеми настроенными вами источниками.

Например, модель `*` в предыдущей конфигурации перечисляет все модели `openai` из каталога, такие как `gpt-4o` и `gpt-5-mini`.

- **Преобразования моделей**: agentgateway обращает преобразование `model`, чтобы перечислить имена, передаваемые клиентами. Например, `openai/*` с `llmRequest.model.stripPrefix("openai/")` возвращает имена вида `openai/gpt-4o`. Agentgateway умеет обращать `stripPrefix`, `stripSuffix` и преобразования, добавляющие постоянную строку до или после имени модели.
- **Ключи API**: agentgateway фильтрует список по `allowedModels` ключа API, от имени которого отправлен запрос.
- **Нераскрытые шаблоны**: agentgateway возвращает сам шаблон, если для провайдера нет записей каталога, как обычно бывает у провайдера `custom`. Шаблон также сохраняется, если задана фиксированная модель провайдера или используется необратимое преобразование.
- **Нет совпадений**: если записи провайдера есть в каталоге, но ни одна не соответствует шаблону, agentgateway исключает модель из списка.

Чтобы вместо этого перечислять настроенные имена, как в версии 1.5, задайте `llm.discovery: disabled`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  discovery: disabled
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```

## Использование API {#using-the-api}

Отправьте запрос к `/v1/models`, чтобы получить список моделей agentgateway. Agentgateway формирует список из конфигурации и каталога моделей, не обращаясь к провайдеру.

Чтобы вернуть только первые модели списка, добавьте параметр запроса `limit`. Для поиска одной модели по идентификатору отправьте запрос к `/v1/models/<model-id>` или `/models/<model-id>`. Если модели нет, возвращается совместимая с OpenAI ошибка `model_not_found`.

{{< tabs >}}
{{% tab name="Curl" %}}

```shell
curl 'http://localhost:4000/v1/models'
```

{{% /tab %}}
{{% tab name="Другие" %}}

[Другие интеграции с клиентами LLM]({{< link-hextra path="/integrations/llm/clients/" >}}).

{{% /tab %}}
{{< /tabs >}}
