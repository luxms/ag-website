---
title: Ключи API провайдеров
weight: 40
description: Задавайте и ротируйте ключи API, используемые agentgateway для аутентификации у провайдеров LLM.
prev: /llm/providers
---

Ключи API провайдеров аутентифицируют agentgateway в сервисах LLM, например OpenAI или Anthropic. Утечка ключа позволяет злоумышленникам выполнять запросы за ваш счёт.

Клиенты могут аутентифицироваться с помощью [виртуальных ключей]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}). Перед отправкой запроса agentgateway заменяет виртуальный ключ ключом провайдера.

Это руководство описывает ключи в конфигурации, переменные окружения, файлы, секреты Kubernetes и сквозную передачу токенов. О замене существующего ключа см. [Ротация ключа провайдера](#rotate).

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Настройка прокси agentgateway {#configure-your-agentgateway-proxy}

Задайте ключ API провайдера через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Запустите agentgateway с конфигурацией, содержащей раздел `llm`. Модель и её ключ API вы добавите через веб-интерфейс.

   ```sh
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models: []
   EOF
   agentgateway -f config.yaml
   ```

2. Откройте **LLM** > **Models** в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
3. В списке **Provider** выберите **OpenAI**.
4. Оставьте `openai/*` в поле **Incoming model match** и **Strip openai/** в поле **Outgoing model**.
5. В поле **Provider API key** выберите один из следующих вариантов.
   * **API key**: введите сам ключ, например `sk-proj....`. Веб-интерфейс записывает его непосредственно в `params.apiKey`. Это наименее безопасный вариант; используйте его только для быстрых проверок.
   * **Env var**: введите имя переменной окружения, например `OPENAI_API_KEY`. Веб-интерфейс записывает `apiKey: $OPENAI_API_KEY`. Переменная должна быть задана в окружении agentgateway, иначе сохранение завершается ошибкой.
   * **File**: введите путь к файлу ключа, например `/etc/agentgateway/openai-key.txt`. Веб-интерфейс записывает `apiKey: {file: <path>}`. Agentgateway отслеживает изменения файла и перезагружает конфигурацию, поэтому новый ключ применяется без перезапуска. Этот вариант отличается от шагов **File** на вкладке **Файл конфигурации**, где используется `auth.key.value.file` и изменённый ключ считывается при следующем запросе.
   * **Unset**: не задавать учётные данные провайдера.

   {{< reuse-image src="img/ui-llm-model-prefixed.png" srcDark="img/ui-llm-model-prefixed-dark.png" alt="Панель добавления модели с провайдером OpenAI, шаблоном openai/* по умолчанию, переменной OPENAI_API_KEY и Strip openai/ для исходящей модели" >}}

6. Нажмите **Save model**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Выберите способ передачи ключа.

{{< tabs >}}

{{% tab name="В конфигурации" %}}

Ключ API можно указать непосредственно в конфигурации agentgateway. Это наименее безопасный вариант; используйте его только для быстрых проверок.

1. Настройте прокси agentgateway и введите ключ непосредственно в поле `params.apiKey`.
   ```yaml
   cat <<EOF > config.yaml
   # yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "openai/*"
       provider: openAI
       params:
         apiKey: "sk-proj...."
       transformation:
         model: llmRequest.model.stripPrefix("openai/")
   EOF
   ```

{{% /tab %}}
{{% tab name="Переменная окружения" %}}

1. Получите токен провайдера LLM, например ключ API OpenAI, и сохраните его в переменной окружения.
   ```sh
   export OPENAI_API_KEY=<your-api-key>
   ```

2. Настройте прокси agentgateway со ссылкой на эту переменную окружения. Agentgateway автоматически подставляет значение из окружения.
   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "openai/*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
       transformation:
         model: llmRequest.model.stripPrefix("openai/")
   EOF
   ```

{{% /tab %}}
{{% tab name="Файл" %}}

Сохраните ключ в файле на хосте шлюза. Agentgateway отслеживает изменения файла, поэтому ротация не требует перезапуска.

1. Сохраните ключ в файле, доступном для чтения только пользователю, запускающему agentgateway.
   ```sh
   printf '%s' "<your-api-key>" > openai-key
   chmod 600 openai-key
   ```

2. Настройте agentgateway на чтение файла. Относительные пути разрешаются от каталога запуска agentgateway. В промышленной среде используйте абсолютный путь.
   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "openai/*"
       provider: openAI
       auth:
         key:
           value:
             file: openai-key
       transformation:
         model: llmRequest.model.stripPrefix("openai/")
   EOF
   ```

   Клиенты аутентифицируются отдельными ключами. О настройке см. [Виртуальные ключи]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}).
{{% /tab %}}
{{% tab name="Секрет Kubernetes или сквозная передача токена" %}}

При развёртывании в Kubernetes можно хранить ключ API в секрете Kubernetes или передавать токен насквозь через `Authorization` либо другой заголовок.

Подробнее см. [документацию agentgateway для Kubernetes](https://agentgateway.dev/docs/kubernetes/latest/documentation/llm/api-keys/).

{{% /tab %}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

## Ротация ключа провайдера {#rotate}

Ротируйте ключи провайдеров регулярно, по требованию провайдера или при подозрении на утечку. Клиентам с [виртуальными ключами]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}) менять конфигурацию не требуется.

1. Создайте новый ключ API в консоли провайдера LLM. Пока оставьте старый ключ активным.
2. Замените ключ на шлюзе способом, соответствующим вашей конфигурации.

   | Вариант | Замена ключа | Нужен перезапуск |
   | -- | -- | -- |
   | Файл (`auth.key.value.file` или `params.apiKey: {file: <path>}`) | Замените содержимое файла. При `auth.key.value.file` новый ключ применяется к следующему запросу. Для файла `params.apiKey` agentgateway обнаруживает изменение и перезагружает конфигурацию. | Нет |
   | В конфигурации | Измените ключ в файле конфигурации. Agentgateway перезагружает файл при изменении. | Нет |
   | Переменная окружения | Задайте переменной новый ключ и перезапустите agentgateway. | Да |

3. Отправьте запрос через agentgateway и убедитесь, что он успешно выполняется с новым ключом. Если шлюз требует [виртуальные ключи]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}), добавьте заголовок `Authorization: Bearer <virtual-key>`.

   ```sh
   curl -s http://localhost:4000/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{"model": "openai/gpt-4o-mini", "messages": [{"role": "user", "content": "Hello!"}]}' | jq .
   ```

   Пример вывода:

   ```json
   {
     "choices": [{
       "message": {
         "role": "assistant",
         "content": "Hello! How can I help you today?"
       }
     }]
   }
   ```

4. Отзовите старый ключ в консоли провайдера LLM.

## Дальнейшие действия {#next-steps}

{{< cards >}}
  {{< card path="/documentation/llm/cost-controls/virtual-keys/" title="Виртуальные ключи" subtitle="Защита ключей провайдеров с необязательными бюджетами и учётом использования" >}}
{{< /cards >}}
