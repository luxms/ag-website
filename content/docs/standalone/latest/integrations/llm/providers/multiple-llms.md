---
title: Несколько провайдеров LLM
weight: 30
description: Определите общие конфигурации провайдеров LLM и ссылайтесь на них из нескольких моделей, чтобы не дублировать параметры подключения и аутентификации.
---

## Повторное использование конфигурации провайдера {#reusable-provider-configuration}

Используйте общую конфигурацию провайдера, чтобы не дублировать параметры подключения и аутентификации в нескольких моделях. Определите именованные настройки по умолчанию в `llm.providers[]` и ссылайтесь на них из записей `llm.models[]` через `provider.reference`. Общего провайдера можно настроить через веб-интерфейс или файл конфигурации.

{{< reuse "agw-docs/snippets/model-exposure-patterns-tip.md" >}}

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы создать общего провайдера и две модели в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают ту же конфигурацию, что и вкладка **Файл конфигурации**.

1. Задайте ключ API в переменной окружения `OPENAI_API_KEY`. При сохранении веб-интерфейс проверяет наличие переменной.

   ```sh
   export OPENAI_API_KEY='<your-api-key>'
   ```

2. {{< reuse "agw-docs/standalone/llm/providers/ui-start-empty-llm.md" >}}
3. Создайте общего провайдера.
   1. Откройте **LLM** > **Providers**, например [http://localhost:15000/ui/llm/providers](http://localhost:15000/ui/llm/providers), и нажмите **Add provider**.
   2. Введите `openai-prod` в поле **Provider name**.
   3. Оставьте **OpenAI** в поле **Provider**.
   4. В поле **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`.

      {{< reuse-image src="img/ui-llm-add-provider.png" srcDark="img/ui-llm-add-provider-dark.png" alt="Панель добавления провайдера с именем openai-prod, выбранным OpenAI и ключом API из переменной окружения OPENAI_API_KEY" >}}

   5. Нажмите **Save provider**.
4. Создайте модель `fast`.
   1. Откройте **LLM** > **Models** и нажмите **Add model**.
   2. В списке **Provider** выберите **openai-prod** с отметкой **configured**.
   3. В поле **Incoming model match** замените значение по умолчанию `openai-prod/*` на `fast`.
   4. В поле **Outgoing model** выберите **Explicit** и введите `gpt-4o-mini`.
   5. Нажмите **Save model**.
5. Повторите предыдущий шаг для модели `smart` с исходящей моделью `gpt-4o`.

Столбец **Used by** страницы **LLM** > **Providers** перечисляет модели, ссылающиеся на каждого провайдера. Веб-интерфейс записывает провайдера как `openai`, а не `openAI`. Agentgateway принимает оба значения.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
llm:
  providers:
  - name: openai-prod
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
  models:
  - name: fast
    provider:
      reference: openai-prod
    params:
      model: gpt-4o-mini
  - name: smart
    provider:
      reference: openai-prod
    params:
      model: gpt-4o
```
{{% /tab %}}
{{< /tabs >}}

В этом примере `smart` наследует ключ API бэкенда из `llm.providers[]` и меняет только имя модели.

В именованных провайдерах можно хранить общие параметры подключения: аутентификацию, переопределения хоста и пути, [TLS]({{< link-hextra path="/integrations/llm/providers/#upstream-tls" >}}) и другие настройки моделей по умолчанию.
Именованные провайдеры могут хранить общие настройки бэкенда: аутентификацию, переопределения хоста и пути или другие значения по умолчанию для моделей. Храните общие значения в `llm.providers[]`, а в `llm.models[]` задавайте только отличия отдельных моделей.
