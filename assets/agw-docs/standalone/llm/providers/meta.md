Настройте Meta как провайдера LLM в agentgateway. Преднастройка `meta` поддерживает API Chat Completions, Messages и Responses.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

Вам нужны agentgateway 1.6.0 или выше и ключ Meta Model API. Создайте ключ в [панели Meta Model API](https://dev.meta.ai/).

## Конфигурация {#configuration}

Используйте преднастройку `meta` для маршрутизации запросов в Meta Model API. Она задаёт URL провайдера и поддерживаемые форматы запросов.

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Добавьте модель через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы добавить модель в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают ту же модель, что и вкладка **Файл конфигурации**.

1. Задайте ключ API в переменной окружения `META_API_KEY`. При сохранении модели веб-интерфейс проверяет наличие этой переменной.

   ```sh
   export META_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
4. В списке **Provider** выберите **Meta**.
5. Оставьте значение по умолчанию `meta/*` в поле **Incoming model match**.
6. В поле **Provider API key** выберите **Env var** и введите `META_API_KEY`.
7. В поле **Outgoing model** оставьте **Strip meta/**. Этот вариант удаляет префикс `meta/` перед отправкой запроса. Чтобы направлять все запросы к одной модели, выберите **Explicit** и введите имя модели, например `muse-spark-1.3`. Этот вариант задаёт `params.model`.

   {{< reuse-image src="img/ui-llm-add-model-meta-prefix.png" srcDark="img/ui-llm-add-model-meta-prefix-dark.png" alt="Панель добавления модели с провайдером Meta, шаблоном meta/* для входящих запросов и ключом API из переменной окружения META_API_KEY" >}}

8. Нажмите **Save model**.

{{< reuse "agw-docs/standalone/llm/providers/ui-add-model-notes.md" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/llm/providers/meta-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/standalone/llm/providers/meta-config-1.6-earlier.md" >}}
{{% /version %}}

## Пример запроса {#example-request}

Из другого терминала отправьте запрос Chat Completions шлюзу. Пример использует `muse-spark-1.3`, как в [быстром старте Meta](https://dev.meta.ai/docs/cookbook/quickstart-chat-completions). Выберите модель, доступную вашей учётной записи Meta.

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "meta/muse-spark-1.3",
    "messages": [{"role": "user", "content": "Hello from Meta!"}]
  }'
```
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
```sh
curl http://localhost:4000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "muse-spark-1.3",
    "messages": [{"role": "user", "content": "Hello from Meta!"}]
  }'
```
{{% /version %}}

<!-- The meta-validate test checks configuration parsing only. This request needs
     a real Meta API key and is intentionally excluded from that test. -->
