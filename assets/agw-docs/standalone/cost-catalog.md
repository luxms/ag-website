Agentgateway может отслеживать расходы LLM, сопоставляя провайдера, модель и число токенов каждого запроса с тарифами за токены.

Agentgateway автоматически извлекает использование токенов из поддерживаемых API LLM. {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}Для перевода числа токенов в стоимость настройте каталог стоимости моделей.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}Для перевода числа токенов в стоимость agentgateway использует каталог моделей. Встроенный каталог задаёт цены распространённых публичных моделей, а вы можете добавить свои источники.{{< /version >}} Каталог сопоставляет имена провайдеров и моделей с ценами, позволяя добавлять рассчитанную стоимость в долларах к журналам, трассировкам, метрикам и выражениям CEL.

{{< version exclude-if="1.5.x" >}}Для моделей документов и оптического распознавания символов (OCR), сообщающих число страниц, например Mistral OCR на `/v1/ocr`, каталог также может оценивать каждую обработанную страницу. Шлюз `llm.models` автоматически распознаёт запросы `/v1/ocr`. На маршруте с бэкендом `ai` сопоставьте путь с типом маршрута `detect` в `policies.ai.routes`, например `"/v1/ocr": detect`. Иначе запрос разбирается как chat completion и завершается ошибкой.{{< /version >}}

> [!NOTE]
> Анализ стоимости выполняется по доступным данным и может не совпадать со счётом провайдера, например при изменении цен, индивидуальных тарифах, неудачных запросах или специальных правилах биллинга.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Настройка каталога моделей {#configure-a-model-catalog}

{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" %}}
Используйте `config.modelCatalog` для загрузки одного или нескольких файлов каталога. Записи объединяются по порядку, более поздние имеют приоритет. Можно начать с импортированного публичного каталога и добавить локальные переопределения договорных цен, внутренних моделей или псевдонимов провайдеров.
{{% /version %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" %}}
Используйте `config.modelCatalog` для загрузки одного или нескольких файлов каталога. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} также поставляется со встроенным каталогом: распространённые публичные модели получают цены без настройки. Встроенный каталог фиксируется при сборке версии agentgateway. Добавьте источники для новых моделей, договорных цен, внутренних моделей и псевдонимов провайдеров.

Прокси объединяет встроенный каталог и ваши источники в один каталог.

- **Базовый каталог**: каталог с временной меткой `metadata.generatedAt` — полный базовый каталог. Она есть во встроенном каталоге и в каталогах, созданных `agctl catalog import` или кнопкой **Refresh base costs**. Прокси использует только базовый каталог с самой новой меткой, игнорируя остальные. Поэтому свежий импорт заменяет встроенный каталог.
- **Дополнительные слои**: каталог без `metadata` применяется поверх базового. Прокси применяет такие слои в порядке перечисления. Поздний слой имеет приоритет на уровне модели.

> [!CAUTION]
> Прокси без предупреждения игнорирует импортированные каталоги старше встроенного. Если встроенный содержит нужные тарифы, импортированный можно удалить. Для собственных тарифов не задавайте `metadata`: тогда каталог применяется дополнительным слоем независимо от возраста.
{{% /version %}}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Загрузить каталог можно через интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
1. Откройте **LLM** > **Costs** в [интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), например [http://localhost:15000/ui/llm/costs](http://localhost:15000/ui/llm/costs).
2. Нажмите **Refresh base costs**. Интерфейс скачивает каталог agentgateway в файл `base-costs.json` рядом с файлом конфигурации и добавляет его в `config.modelCatalog`. Файл появляется в таблице **Catalog sources**.

   {{< reuse-image src="img/ui-cost-catalog.png" srcDark="img/ui-cost-catalog-dark.png" alt="Страница LLM Costs с источниками каталога стоимости и собственными переопределениями цен" >}}

   > [!CAUTION]
   > Если `config.modelCatalog` уже содержит файл, обновление записывает каталог в первый указанный файл, заменяя содержимое. Храните свои тарифы в последующих файлах или **Custom costs**, а не в первом файле.

Интерфейс не может добавить самостоятельно написанный файл каталога. Используйте вкладку **Файл конфигурации**. Об обновлении см. [Импорт стоимости через интерфейс](#import-costs-ui).

Возможность сохранения зависит от режима хранения. Подробнее см. [Сохранение изменений из интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/cost-catalog-configure.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/standalone/cost-catalog-configure.md" >}}
{{% /version %}}

После загрузки каталога запросы с определённой ценой содержат данные стоимости. Журнал доступа включает `agw.ai.usage.cost.total`, а CEL предоставляет `llm.cost` и `llm.costRates`. {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}Метаданные каталога для определённой модели доступны как `llm.model`.{{< /version >}}

Общая настройка телеметрии LLM описана в разделе [Наблюдение за трафиком]({{< link-hextra path="/documentation/llm/observability/" >}}).

## Импорт стоимости (agctl) {#import-costs-agctl}

<!-- The merged `--source` list is new in 1.6. Every gate in this file must keep
     include/exclude as a complete, matching pair — shortening either to "1.5.x"
     would also match 1.4.x and older, and adding "main" would need an edit every
     release. -->
Используйте `agctl {{< reuse "agw-docs/versions/agctl-catalog-cmd.md" >}} import` для генерации файла каталога. {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}Команда читает поддерживаемый источник цен; по умолчанию это `models.dev`.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}Флаг `--source` принимает список через запятую. Источники объединяются по порядку: поздний накладывается на ранний. По умолчанию используется `models.dev,aws-bedrock-mantle`: задаются цены всех поддерживаемых прокси провайдеров, затем теги моделей Amazon Bedrock.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}Значение по умолчанию также включает `vertex-pricing` с ценами уровней обслуживания Vertex AI.{{< /version >}}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" %}}
Источник — каталог для импорта, а не провайдер LLM: он охватывает одного или нескольких провайдеров и добавляет тарифы, теги либо оба вида данных. Используйте `--providers` для импорта подмножества провайдеров источника.

| Источник | Добавляемые данные |
|--------|---------------------|
| `models.dev` | Тарифы всех поддерживаемых прокси провайдеров из [models.dev](https://models.dev). |
| `aws-bedrock-mantle` | Только теги моделей Amazon Bedrock из карточек моделей AWS, без тарифов. Теги указывают конечную точку модели — `runtime` или `mantle` — и форматы запросов, принимаемые Mantle. |
| `github` | Поддерживаемый проектом каталог [agentgateway.dev/model-catalog](https://agentgateway.dev/model-catalog). Охватывает модели, отслеживаемые agentgateway, а не весь список models.dev. Не импортируется по умолчанию. |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
| `vertex-pricing` | Тарифы уровней обслуживания моделей Vertex AI Gemini из цен Google Cloud. Дополняет модели, уже добавленные предыдущими источниками. |{{< /version >}}
{{% /version %}}

```sh
mkdir -p costs
agctl {{< reuse "agw-docs/versions/agctl-catalog-cmd.md" >}} import --out ./costs/catalog.json
```

Чтобы уменьшить каталог, импортируйте только используемых провайдеров. {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}Следующие идентификаторы провайдеров совпадают в обоих источниках.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}Следующие идентификаторы совпадают в источниках `models.dev` и `github`.{{< /version >}}

```sh
agctl {{< reuse "agw-docs/versions/agctl-catalog-cmd.md" >}} import \
  --providers anthropic,mistral,openai \
  --out ./costs/catalog.json
```

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}
> [!IMPORTANT]
> Флаг `--providers` принимает идентификаторы провайдеров импортируемого источника, а источники именуют некоторых провайдеров по-разному. Источник `github` использует идентификаторы agentgateway, например `gcp.gemini` и `aws.bedrock`, а `models.dev` — свои, например `google` и `amazon-bedrock`. Неизвестный идентификатор тоже обрабатывается по-разному: `models.dev` завершается с `no providers matched`, а `github` сообщает `imported 0 providers` и записывает каталог без этого провайдера. Список `--providers` без Bedrock также делает вклад `aws-bedrock-mantle` пустым. Проверьте список провайдеров в сгенерированном файле перед загрузкой.
{{< /version >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}
{{< reuse "agw-docs/snippets/model-catalog-import-options.md" >}}
{{< /version >}}

Все флаги приведены в справочнике {{< version include-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}[`agctl costs import`]({{< link-hextra path="/reference/agctl/agctl-costs-import/" >}}){{< /version >}}{{< version exclude-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}[`agctl catalog import`]({{< link-hextra path="/reference/agctl/agctl-catalog-import/" >}}){{< /version >}}.

## Импорт стоимости через интерфейс {#import-costs-ui}

Каталогом стоимости также можно управлять во встроенном [интерфейсе]({{< link-hextra path="/documentation/setup/ui/" >}}).

{{< version include-if="1.5.x,1.4.x,1.3.x" >}}

> [!WARNING]
> Поведение кнопки **Refresh base costs** меняется в версии 1.6 и новее. Вместо каталога из `models.dev` она скачивает каталог из ветки `main` репозитория agentgateway. Существующие каталоги продолжают работать, но не обновляйте каталог через интерфейс до перехода на версию 1.6 или новее.
{{< /version >}}

1. Откройте [страницу стоимости](http://localhost:15000/ui/llm/costs) (**LLM > Costs**). Она показывает **Catalog sources** (файлы и ConfigMap, объединяемые по порядку) и встроенные переопределения **Custom costs**.

   {{< reuse-image-light src="img/ui-cost-catalog.png" alt="Страница LLM Costs с источниками каталога и собственными переопределениями цен" >}}
   {{< reuse-image-dark srcDark="img/ui-cost-catalog-dark.png" alt="Страница LLM Costs с источниками каталога и собственными переопределениями цен" >}}

2. Нажмите **Refresh base costs**. {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}Интерфейс скачивает публичный каталог models.dev и настраивает `modelCatalog`.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}Интерфейс скачивает каталог моделей agentgateway, отслеживающий ветку `main` репозитория, и настраивает `modelCatalog`. В каталоге `main` могут появиться поля после выпуска вашей версии. Чтобы обновление продолжало работать, agentgateway игнорирует неизвестные поля и отбрасывает уровни цен с неприменимым условием.{{< /version >}}

3. Для корректировки цены модели нажмите **Edit** в **Custom costs** и добавьте встроенное переопределение без изменения файлов каталога.

{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" %}}
При первой настройке новой конфигурации интерфейс выполняет обновление автоматически.
{{% /version %}}

После загрузки каталога тот же интерфейс визуализирует оценённый трафик. Подробнее см. [Панель стоимости]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/" >}}).

## Переопределение записей каталога {#override-catalog-entries}

Если ваши цены отличаются от импортированных публичных, добавьте ещё один файл после импортированного. Поздние источники переопределяют ранние. {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}Не задавайте поле `metadata` в файле переопределений, чтобы он применялся как дополнительный слой. Подробнее см. [Настройка каталога моделей](#configure-a-model-catalog).{{< /version >}}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< tabs >}}
{{% tab name="Интерфейс" %}}
1. Откройте **LLM** > **Costs** и нажмите **Edit** в разделе **Custom costs**.
2. Нажмите **Add model cost** и введите **Provider** и **Model**, например `openai` и `gpt-4o-mini`.
3. Введите тарифы в долларах за 1 млн токенов для **Input** и **Output**, например `0.15` и `0.60`, и при необходимости для **Cache read** и **Cache write**.

   {{< reuse-image src="img/ui-llm-costs-custom.png" srcDark="img/ui-llm-costs-custom-dark.png" alt="Страница LLM Costs с редактированием Custom costs и строкой openai gpt-4o-mini с ценами входа 0.15 и выхода 0.60" >}}

4. Нажмите **Save**.

Интерфейс записывает собственные цены как источник каталога `inline` в конце `config.modelCatalog`, а не отдельным файлом. Как и поздний файл, встроенный источник переопределяет предыдущие.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/cost-catalog-override.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/standalone/cost-catalog-override.md" >}}
{{% /version %}}

Используйте переопределения для договорных цен, внутренних моделей и моделей, отсутствующих в импортированном каталоге.

{{% version include-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
Также можно загрузить файлы каталога переменной окружения `MODEL_CATALOG_PATHS`. Задайте список путей через запятую.

```sh
MODEL_CATALOG_PATHS=./costs/catalog.json,./costs/overrides.json agentgateway -f config.yaml
```

> [!WARNING]
> При заданном `MODEL_CATALOG_PATHS` он заменяет все источники `config.modelCatalog`. Используйте только один из механизмов.
{{% /version %}}

{{% version exclude-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
> [!WARNING]
> Переменная окружения `MODEL_CATALOG_PATHS` удалена. Agentgateway игнорирует её без ошибки, поэтому загруженный таким способом каталог перестаёт применяться. Перечислите файлы в `config.modelCatalog`.
{{% /version %}}

## Использование данных стоимости {#use-cost-data}

При совпадении запроса с записью каталога agentgateway заполняет поля CEL:

- `llm.cost`: рассчитанная стоимость запроса в долларах. Включает `total` и компоненты по типам токенов, например `input`, `output`, `cacheRead`, `cacheWrite`, `reasoning`, `inputAudio` и `outputAudio`.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}} Компоненты также включают `pages`, `cacheWriteDetails` и `audioDuration`.{{< /version >}} Не задано, если стоимость модели определить нельзя.
- `llm.costRates`: применённые тарифы в долларах за 1 000 000 токенов. Включает те же поля по типам токенов при наличии. Не задано, если стоимость модели определить нельзя.
{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
- `llm.model`: метаданные каталога определённой модели, включая `id`, `tags`, `limits`, `modalities`, `capabilities` и `reasoning`. Не задано, если ни одна запись не соответствует провайдеру и модели запроса.
{{< /version >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}`llm.cost.cacheWriteDetails` сообщает стоимость записи в кеш промптов Anthropic на 1 час и OpenAI на 12 часов. Подробнее см. [Запись в кеш по TTL](#cache-write-details).{{< /version >}}

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}Если ответ Anthropic Messages сообщает `usage.iterations`, стоимость вычисляется отдельно для каждой итерации. Если итерация указывает `model` с точным совпадением в каталоге, её токены оцениваются по этой записи. Иначе используется модель ответа. Стоимость запроса — сумма стоимостей итераций.{{< /version >}}

{{< version exclude-if="1.7.x,1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}При поиске стоимости сначала используется модель из ответа, если она указана. Для Azure может использоваться значение заголовка `x-ms-served-model`. Имена моделей Azure переводятся в нижний регистр. Поиск также пробует имя без даты версии в суффиксе `-YYYY-MM-DD` или `-YYYYMMDD`. Если в каталоге нет подходящей записи, поиск использует модель запроса, а затем `llm.originalModel`. Такой порядок позволяет оценивать стоимость трафика, когда имя модели меняется из-за виртуальных моделей, псевдонимов, переопределений провайдера, преобразований тела запроса или датированных имён моделей в ответах Azure.{{< /version >}}

{{< version exclude-if="1.5.x" >}}Для моделей документов с постраничной оплатой `llm.cost.pages` сообщает компонент стоимости страниц, а `llm.costRates.perPage` — применённый тариф в долларах за страницу.{{< /version >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}Для аудиомоделей с оплатой по длительности `llm.cost.audioDuration` сообщает компонент стоимости аудио, а `llm.costRates.perAudioMinute` — применённый тариф в долларах за минуту. Для запросов транскрипции и перевода `llm.audioSeconds` содержит сообщённую провайдером длительность в секундах, даже если цену определить нельзя. Пример см. в разделе [Аудио]({{< link-hextra path="/documentation/llm/api-types/audio/" >}}).{{< /version >}}

Журнал доступа содержит `agw.ai.usage.cost.total` только для запросов LLM с определённой ценой. Если модель оценить нельзя, поле отсутствует.
Трассировки всегда включают полную детализацию:
* `agw.ai.usage.cost.total`
* `agw.ai.usage.cost.input`
* `agw.ai.usage.cost.output`
* `agw.ai.usage.cost.cache_read`
* `agw.ai.usage.cost.cache_write`
* `agw.ai.usage.cost.reasoning`
* `agw.ai.usage.cost.input_audio`
* `agw.ai.usage.cost.output_audio`
{{< version exclude-if="1.5.x" >}}* `agw.ai.usage.cost.pages`{{< /version >}}
{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}* `agw.ai.usage.cost.audio_duration`{{< /version >}}

Эти данные загружаются в контекст CEL, поэтому их можно выводить явно.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    add:
       # Add the input cost
       input_cost: llm.cost.input
       # Add ALL cost variables, as `cost.input`, `cost.output`, etc.
       cost: flatten(llm.cost)
```

Запрос с определённой ценой создаёт запись журнала доступа с данными стоимости.

```console
... protocol=llm gen_ai.provider.name=openai gen_ai.request.model=gpt-4o-mini
gen_ai.usage.input_tokens=14 gen_ai.usage.output_tokens=6 agw.ai.usage.cost.total=0.0000057 ...
```

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
### Запись в кеш по TTL {#cache-write-details}

Anthropic и OpenAI тарифицируют запись в кеш промптов по времени жизни записи (TTL). {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} отдельно оценивает два увеличенных TTL: запись Anthropic на 1 час (`1h`) и OpenAI Responses API на 12 часов (`12h`).

Данные стоимости выделяют эти записи отдельно от остальных записей в кеш.

- `llm.cost.cacheWrite` охватывает только запись без увеличенного TTL, например Anthropic на 5 минут.
- `llm.cost.cacheWriteDetails` сопоставляет TTL со стоимостью. Карта содержит только TTL с ненулевой стоимостью, поэтому у запроса без записей с увеличенным TTL она пуста.
- `llm.costRates.cacheWriteDetails` сопоставляет TTL с тарифом каталога. TTL, использующий тариф `cacheWrite`, не имеет ключа.
- Трассировки добавляют `agw.ai.usage.cost.cache_write_details.1h` и `agw.ai.usage.cost.cache_write_details.12h` только при ненулевой стоимости.

Ключи начинаются с цифры: читайте их индексным синтаксисом, например `llm.cost.cacheWriteDetails['1h']`. Поиск отсутствующего ключа завершается ошибкой, и журнал доступа опускает поле. Чтобы вместо этого записать `0`, сначала проверьте наличие ключа.

Для задания тарифов и журналирования стоимости записи на 1 час выполните шаги:

1. Добавьте карту `cacheWriteDetails` в `rates` модели или `rates` уровня. Записи с неуказанным TTL используют тариф `cacheWrite`. Встроенный каталог уже задаёт эти тарифы многим моделям Anthropic и OpenAI.

   ```json
   {
     "providers": {
       "anthropic": {
         "models": {
           "claude-opus-5": {
             "rates": {
               "input": "5",
               "output": "25",
               "cacheRead": "0.5",
               "cacheWrite": "6.25",
               "cacheWriteDetails": { "1h": "10" }
             }
           }
         }
       }
     }
   }
   ```

2. Добавьте стоимость записи на 1 час как поле журнала доступа. Выражение сначала проверяет ключ, поэтому запросы без таких записей журналируют `0`.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     accessLog:
       add:
         cache_write_1h: "'1h' in llm.cost.cacheWriteDetails ? llm.cost.cacheWriteDetails['1h'] : 0.0"
   ```

3. Отправьте запрос с записью в кеш на 1 час и проверьте поле `cache_write_1h` журнала. Следующая запись относится к запросу, записавшему 400 000 токенов в кеш на 5 минут и 600 000 — на 1 час. Стоимость записи на 1 час — `$6`, на 5 минут — `$2.50`.

   ```console
   ... gen_ai.provider.name=anthropic gen_ai.request.model=claude-opus-5
   gen_ai.usage.cache_creation.input_tokens=1000000 agw.ai.usage.cost.total=8.50075 cache_write_1h=6 ...
   ```
{{% /version %}}

{{% version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" %}}
### Уровни обслуживания {#service-tiers}

Agentgateway приводит уровень обслуживания из каждого ответа LLM к одному из значений: {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}}`standard`, `flex`, `priority` или `reserved`{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}}`standard`, `flex`, `priority`, `reserved`, `ultrafast` или `fast`{{< /version >}}. В выражениях CEL уровень доступен как `llm.serviceTier`.

Расчёт стоимости сопоставляет это значение с уровнями каталога, имеющими поле `serviceTier`. Запросы без записанного уровня используют тарифы `standard`.

| Провайдер | Полученный уровень и нормализованный `llm.serviceTier` |
|---|---|
| OpenAI | `default` преобразуется в `standard`. Значение `flex` сохраняется. `priority` и `fast` преобразуются в `priority`. `scale` преобразуется в `reserved`.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}} Значение `ultrafast` сохраняется.{{< /version >}} |
| Azure | `default` преобразуется в `standard`. Значение `flex` сохраняется. `priority` и `fast` преобразуются в `priority`. `scale` преобразуется в `reserved`. |
| Anthropic | Значения `standard` и `priority` сохраняются.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}} Если в ответе указано `usage.speed: "fast"`, устанавливается уровень `fast`.{{< /version >}} |
| Amazon Bedrock | `default` и `standard` преобразуются в `standard`. {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}}Значения `flex`, `priority` и `reserved` сохраняются.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}}Значения `flex`, `priority`, `reserved` и `ultrafast` сохраняются.{{< /version >}} |
| Gemini | `standard`, `flex` и `priority` не меняются. |
| Vertex AI | `ON_DEMAND` становится `standard`. `ON_DEMAND_FLEX` становится `flex`. `ON_DEMAND_PRIORITY` становится `priority`. `PROVISIONED_THROUGHPUT` становится `reserved`. Модели Claude сообщают уровни Anthropic `standard` и `priority`. |

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}}Значение `fast` в запросах OpenAI и Azure соответствует уровню `priority`. Ответ Anthropic в быстром режиме соответствует отдельному уровню `fast`.{{< /version >}}

Для неуказанных провайдеров или уровней `llm.serviceTier` остаётся незаданным.

Для ответов моделей Claude в Azure AI Foundry применяются правила из строки Azure. У Azure нет уровня с именем `standard`, поэтому при таком значении в ответе Claude поле `llm.serviceTier` остаётся незаданным. Запрос всё равно тарифицируется по ставкам `standard`.

О запросах уровней Bedrock и заголовке ответа для определения уровня см. [Уровень обслуживания]({{< link-hextra path="/integrations/llm/providers/bedrock/#service-tier" >}}).

Для записи уровня в журнал доступа добавьте поле `llm.serviceTier`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    add:
      service_tier: llm.serviceTier
```

Пример журнала доступа для запроса OpenAI, обслуженного на приоритетном уровне:

```console
... gen_ai.provider.name=openai gen_ai.request.model=gpt-4.1 gen_ai.response.model=gpt-4.1
gen_ai.usage.input_tokens=10 gen_ai.usage.output_tokens=2 agw.ai.usage.cost.total=0.000063 service_tier="priority"
```
{{% /version %}}

## Мониторинг поиска в каталоге {#monitor-catalog-lookups}

Каждый поиск стоимости увеличивает счётчик `agentgateway_cost_catalog_lookups_total`. Метрика имеет метки статуса поиска `status`, провайдера, модели запроса и модели ответа.

| Статус | Значение |
|--------|---------|
| `Exact` | Провайдер и модель найдены в каталоге, стоимость определена. |
| `Unpriced` | Модель найдена, но запись каталога не имеет тарифов, например содержит только `tags`. |
| `Missing` | Провайдер или модель не найдены. |
| `NoCatalog` | {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}Каталог не настроен.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}Для поиска не было доступного каталога. Поскольку встроенный каталог загружается всегда, работающий прокси не сообщает этот статус.{{< /version >}} |

Рост `Missing` или `Unpriced` означает запросы к моделям без цены в каталоге. Добавьте отсутствующих провайдеров или модели и перезагрузите каталог.

> [!NOTE]
> В трассировках соответствующий атрибут разрешения стоимости `status` использует значения в нижнем регистре: `exact`, `unpriced`, `missing` и `noCatalog`.

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
## Проверка оценённого трафика через agctl {#agctl}

После запроса LLM используйте [agctl]({{< link-hextra path="/documentation/operations/agctl/" >}}) для просмотра сохранённой стоимости. Команды требуют [базы данных журналов запросов]({{< link-hextra path="/documentation/observability/access-logs/database/" >}}).

```sh
agctl standalone logs --limit 10
agctl standalone analytics --by provider,model --since 1h
```

Пример вывода команды `analytics`:

```text
PROVIDER  MODEL        REQUESTS  ERRORS  TOKENS  COST       AVG TTFT  TOK/S  CACHE HIT
openai    gpt-4o-mini  1         0       19      $0.000007  -         -      0.0%
```

Столбец `COST` таблицы журналов показывает стоимость каждого запроса, а аналитическая сводка суммирует сохранённые значения. Запрос без цены не показывает стоимость. Поэтому низкий или нулевой итог не доказывает оценку всех запросов. Для поиска запросов без цены используйте метрики поиска в каталоге из предыдущего раздела. О временных интервалах и разбивке по удостоверениям см. [Аналитика CLI]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/#cli" >}}).
{{< /version >}}

## Применение бюджетов {#enforce-budgets}

Каталог моделей предоставляет цены для наблюдения за расходами. Для блокировки или ограничения трафика сочетайте эти данные с ограничениями частоты или управлением виртуальными ключами.

- Используйте [ограничение частоты]({{< link-hextra path="/documentation/configuration/resiliency/rate-limits/" >}}) для лимитов запросов или токенов по маршруту, пользователю или ключу API.
- Используйте [виртуальные ключи]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}) для выпуска ключей с индивидуальными ограничениями и атрибуцией.

## Дополнительно: формат каталога {#advanced-catalog-format}

Обычно писать JSON каталога вручную не нужно. Сгенерируйте базовый каталог через `agctl {{< reuse "agw-docs/versions/agctl-catalog-cmd.md" >}} import` или интерфейс и добавляйте переопределения только при необходимости.

{{< reuse "agw-docs/snippets/model-catalog-json-format.md" >}}

{{% version exclude-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
## Теги моделей {#model-tags}

{{< reuse "agw-docs/snippets/model-catalog-tags.md" >}}
{{% /version %}}
