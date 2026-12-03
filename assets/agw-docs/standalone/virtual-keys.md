Храните ключи API провайдеров на шлюзе, а каждому клиенту выдавайте отзывной виртуальный ключ. При необходимости добавьте бюджеты токенов и учёт использования.

## Обзор {#about}

Клиенты используют виртуальные ключи для аутентификации в agentgateway. Перед пересылкой запроса шлюз заменяет виртуальный ключ ключом провайдера. Клиенты не получают ключ провайдера, а провайдер — виртуальный ключ.

У каждого клиента свой ключ, поэтому его доступ можно отозвать без ротации ключа провайдера или перенастройки других клиентов. Ротация ключа провайдера выполняется на хосте шлюза.

### Как работают виртуальные ключи {#how-virtual-keys-work}

{{% reuse "agw-docs/snippets/llm-provider-key-flow.md" %}}

### Вопросы безопасности {#security-considerations}

Хост шлюза хранит все ключи провайдеров. Защищайте его как любое хранилище секретов.

* **Ограничьте доступ к файлам.** Запускайте agentgateway от отдельного пользователя и разрешите чтение файла ключа и конфигурации только ему.
* **Не храните исходные виртуальные ключи.** Сохраняйте `keyHash` каждого ключа вместо исходного `key`, чтобы копия файла конфигурации не содержала пригодных для использования ключей.
* **Шифруйте клиентский трафик.** Виртуальный ключ даёт доступ предъявителю. Обслуживайте клиентов через TLS либо держите шлюз в частной сети.
* **Защитите интерфейс и административный API.** Любой, кто имеет к ним доступ, может создавать и читать виртуальные ключи.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}} Политики доступа к интерфейсу определяют, кто может управлять ключами.{{< /version >}} {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x" >}}Подробнее см. [Защита интерфейса]({{< link-hextra path="/documentation/setup/ui/secure-ui/" >}}).{{< /version >}}
* **Своевременно обновляйте agentgateway**, устанавливая исправления безопасности.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

Также нужен ключ API OpenAI. Примеры читают его из `OPENAI_API_KEY`.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}} О файловых учётных данных и ротации без перезапуска см. [Ключи API провайдеров]({{< link-hextra path="/documentation/llm/api-keys/" >}}).{{< /version >}}

## Настройка виртуальных ключей {#set-up-virtual-keys}

<span id="set-up-virtual-keys-ui"></span><span id="set-up-virtual-keys-config-file"></span>

Включите аутентификацию по ключу API и создайте два виртуальных ключа — для Alice и Bob. Это можно сделать интерактивно во встроенном [интерфейсе]({{< link-hextra path="/documentation/setup/ui/" >}}), {{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}из командной строки через [agctl](#agctl), {{< /version >}}или декларативно в файле конфигурации. Интерфейс удобен для ознакомления и разовых изменений. Для GitOps источником истины служит файл конфигурации.

### Шаг 1. Создайте виртуальные ключи {#step-1-configure-api-key-authentication}

{{< tabs >}}
{{% tab name="Интерфейс" %}}
1. Создайте конфигурацию с моделью LLM, но без аутентификации по ключу API. Аутентификацию и ключи вы добавите через интерфейс.

   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   EOF
   ```

2. Запустите agentgateway.

   ```sh
   agentgateway -f config.yaml
   ```

3. Откройте [http://localhost:15000/ui/llm/keys](http://localhost:15000/ui/llm/keys) (**LLM > Virtual API Keys**).
4. Нажмите **Enable API key auth**. Выберите **Strict** в **Validation mode** и снова нажмите **Enable API key auth**. Строгий режим требует действительного ключа API для всех запросов.
5. Нажмите **New key** и создайте ключ Alice.
   1. Введите `alice` в **Name**.
   2. Для **Key value** выберите **Use custom key** и введите `vk-alice-4f9c2a`. Чтобы ключ сгенерировал agentgateway, оставьте автоматическую генерацию и используйте полученное значение далее.
   3. Раскройте **Metadata**, введите `user` и `alice`, нажмите **Add**.
   4. Нажмите **Save key**.

   {{< reuse-image-light src="img/ui-virtual-keys-new.png" alt="Панель создания виртуального ключа с именем, значением ключа и метаданными" >}}
   {{< reuse-image-dark srcDark="img/ui-virtual-keys-new-dark.png" alt="Панель создания виртуального ключа с именем, значением ключа и метаданными" >}}

6. Скопируйте ключ. {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}В диалоге **Copy your new API key** нажмите **Copy**, затем **Done**. Интерфейс больше не покажет ключ.{{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}В списке ключей нажмите **Copy** для этого ключа.{{< /version >}}
7. Нажмите **New key** и аналогично создайте ключ Bob. Введите `bob` в **Name**, собственный ключ `vk-bob-8d1e7b` и метаданные `user` и `bob`. Затем скопируйте ключ.

   Страница **Virtual API Keys** показывает оба ключа. Здесь можно показать, скопировать, изменить или удалить каждый из них.

   {{< reuse-image-light src="img/ui-virtual-keys-list.png" alt="Страница Virtual API Keys со списком настроенных ключей и метаданных" >}}
   {{< reuse-image-dark srcDark="img/ui-virtual-keys-list-dark.png" alt="Страница Virtual API Keys со списком настроенных ключей и метаданных" >}}

Интерфейс записывает ту же политику `apiKey`, что и вкладка **Файл конфигурации**{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}, с одним отличием: он сохраняет хеш ключа (`keyHash`), а не исходное значение. Для сохранения исходного значения выберите **Store raw key**. При открытии интерфейса по обычному HTTP с хоста, отличного от `localhost`, хеширование недоступно, и всегда сохраняется исходное значение{{< /version >}}. Передайте ключи пользователям для отправки в заголовке `Authorization: Bearer $VIRTUAL_KEY`.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Создайте конфигурацию с аутентификацией по ключу API. Пример создаёт виртуальные ключи Alice и Bob.

```yaml
cat <<'EOF' > config.yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    apiKey:
      mode: strict
      keys:
      - key: vk-alice-4f9c2a
        metadata:
          user: alice
      - key: vk-bob-8d1e7b
        metadata:
          user: bob
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
EOF
```

| Параметр | Описание |
| -- | -- |
| `apiKey.mode` | Режим аутентификации по ключу API. `strict` требует действительного ключа во всех запросах. `optional` (по умолчанию) проверяет ключ при наличии, но разрешает неаутентифицированные запросы. `permissive` никогда не отклоняет запросы: это полезно, если последующие этапы авторизации или журналирования используют утверждения ключа API. |
| `apiKey.keys` | Список ключей API. У каждого есть значение `key` и необязательные `metadata`. |
| `key` | Значение ключа API, включаемое пользователями в заголовок `Authorization: Bearer <key>`. |
| `metadata` | Необязательные метаданные ключа, например идентификатор пользователя или уровень. |
| `models[].name` | Модели, обслуживаемые шлюзом. Используйте `*` для всех моделей провайдера или перечислите имена для ограничения доступа. {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x" >}}Об ограничениях отдельных ключей см. [Ограничение доступа к моделям](#restrict-model-access).{{< /version >}} |
| `params.apiKey` | Ключ провайдера, заменяющий виртуальный ключ в исходящих запросах.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}} О ротации через файл без перезапуска см. [Ротация ключа провайдера]({{< link-hextra path="/documentation/llm/api-keys/#rotate" >}}).{{< /version >}} |

Запустите agentgateway.

```sh
agentgateway -f config.yaml
```
{{% /tab %}}
{{< /tabs >}}

### Шаг 2. Проверьте виртуальные ключи {#step-3-test-the-virtual-keys}

Проверить ключи можно на площадке интерфейса или через curl. Оба способа одинаково работают для ключей, созданных через интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Площадка" %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
1. Откройте **LLM** > **Chat Playground** в интерфейсе, например [http://localhost:15000/ui/llm/playground](http://localhost:15000/ui/llm/playground).
2. Если отображается уведомление **Browser access is not allowed**, нажмите **Apply CORS**. Интерфейс добавляет политику CORS для своего адреса в `llm.policies`, чтобы площадка могла обращаться к шлюзу из браузера.
3. Введите `{{< reuse "agw-docs/snippets/openai-model.md" >}}` в **Specific model**. Модель `*` принимает любое имя модели, поэтому площадке нужно конкретное имя для отправки.
4. В списке **Virtual API key** выберите ключ Alice. Список содержит только ключи, сохранённые в исходном виде. Если сохранён хеш, выберите **Raw value** и вставьте ключ Alice в **Raw API key**.
5. Введите `Hello!` в **User message** и нажмите **Send**. Убедитесь, что появился ответ модели.
6. В списке **Virtual API key** выберите **Raw value**, введите `invalid-key` в **Raw API key**. Отправьте сообщение снова. Убедитесь, что площадка показывает **Playground request failed** с ошибкой `authentication failed`.
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Шаги для площадки требуют agentgateway 1.7 или новее. Используйте вкладку **curl**.
{{% /version %}}
{{% /tab %}}
{{% tab name="curl" %}}
1. Отправьте запрос с ключом API Alice и убедитесь в успехе.

   ```sh
   curl -s http://localhost:4000/v1/chat/completions \
     -H "Authorization: Bearer vk-alice-4f9c2a" \
     -H "Content-Type: application/json" \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [{"role": "user", "content": "Hello!"}]
     }' | jq .
   ```

   Пример успешного ответа:
   ```json
   {
     "choices": [{
       "message": {
         "role": "assistant",
         "content": "Hello! How can I help you today?"
       }
     }],
     "usage": {
       "prompt_tokens": 10,
       "completion_tokens": 9,
       "total_tokens": 19
     }
   }
   ```

2. Отправьте запрос без действительного ключа API. Убедитесь, что он отклонён со статусом 401.

   ```sh
   curl -s -o /dev/null -w "%{http_code}" http://localhost:4000/v1/chat/completions \
     -H "Authorization: Bearer invalid-key" \
     -H "Content-Type: application/json" \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [{"role": "user", "content": "Hello!"}]
     }'
   ```

   Ожидаемый ответ:
   ```
   HTTP/1.1 401 Unauthorized
   ```
{{% /tab %}}
{{< /tabs >}}

## Управление доступом клиентов {#manage-client-access}

Управляйте доступом отдельных клиентов без перенастройки остальных.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}} Можно также менять ключ провайдера без изменений у клиентов.{{< /version >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x" >}}
### Ограничение доступа к моделям {#restrict-model-access}

Модель `*` предоставляет все модели провайдера. Чтобы ограничить доступ всем клиентам, замените её записями с конкретными именами моделей.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
1. Откройте **LLM** > **Virtual API Keys** и нажмите **Edit key** для ключа Bob.
2. Раскройте **Model access** и выберите **Selected models**.
3. Введите `{{< reuse "agw-docs/snippets/openai-model.md" >}}` в **Allowed model patterns** и нажмите **Add**.
4. Нажмите **Save key**.
5. В **Chat Playground** выберите ключ Bob, введите `gpt-4o` в **Specific model** и отправьте сообщение. Убедитесь, что площадка показывает **Playground request failed** с сообщением `Model is not allowed for this API key`.
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Шаги интерфейса в этом разделе требуют agentgateway 1.7 или новее. Используйте вкладку **Файл конфигурации**.
{{% /version %}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Для ограничения отдельного ключа добавьте к нему `allowedModels`. Пример оставляет Bob доступ к модели этого руководства.

   ```yaml
   keys:
   - key: vk-alice-4f9c2a
     metadata:
       user: alice
   - key: vk-bob-8d1e7b
     metadata:
       user: bob
     allowedModels:
     - {{< reuse "agw-docs/snippets/openai-model.md" >}}
   ```

2. Отправьте с ключом Bob запрос к модели вне `allowedModels`. Убедитесь, что agentgateway возвращает `403`. Запросы к модели, отсутствующей в `llm.models`, получают `404`.

   ```sh
   curl -s http://localhost:4000/v1/chat/completions \
     -H "Authorization: Bearer vk-bob-8d1e7b" \
     -H "Content-Type: application/json" \
     -d '{"model": "gpt-4o", "messages": [{"role": "user", "content": "Hello!"}]}'
   ```

   Пример вывода:

   ```json
   {"error":{"message":"Model is not allowed for this API key","type":"invalid_request_error","code":"model_not_allowed"}}
   ```
{{% /tab %}}
{{< /tabs >}}

О шаблонах моделей и взаимодействии с бюджетами см. [Ограничение доступа к моделям для ключа]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/per-key/#limit-model-access-per-key" >}}).
{{< /version >}}

### Отзыв виртуального ключа {#revoke-a-virtual-key}

Отзовите доступ одного клиента без перезапуска agentgateway и изменения других ключей.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
1. Откройте **LLM** > **Virtual API Keys**, нажмите **Delete key** для ключа Bob. В диалоге **Delete virtual API key?** нажмите **Delete key**.
2. В **Chat Playground** выберите **Raw value** из списка **Virtual API key** и введите ключ Bob `vk-bob-8d1e7b`. Отправьте сообщение. Убедитесь, что площадка показывает **Playground request failed** с ошибкой `authentication failed`.
3. Восстановите ключ Bob перед примерами бюджетов. Нажмите **New key** и создайте его снова, как на [шаге 1](#step-1-configure-api-key-authentication).
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Шаги интерфейса в этом разделе требуют agentgateway 1.7 или новее. Используйте вкладку **Файл конфигурации**.
{{% /version %}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Удалите запись Bob из `llm.policies.apiKey.keys` и сохраните конфигурацию. Оставьте запись Alice:

   ```yaml
   keys:
   - key: vk-alice-4f9c2a
     metadata:
       user: alice
   ```

2. Отправьте запрос с ключом Bob. Убедитесь, что agentgateway возвращает `401`.

   ```sh
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4000/v1/chat/completions \
     -H "Authorization: Bearer vk-bob-8d1e7b" \
     -H "Content-Type: application/json" \
     -d '{"model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}", "messages": [{"role": "user", "content": "Hello!"}]}'
   ```

   Пример вывода:

   ```
   401
   ```

3. Восстановите ключ Bob перед примерами бюджетов.
{{% /tab %}}
{{< /tabs >}}

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
### Ротация виртуального ключа {#rotate-a-virtual-key}

Замените ключ клиента, например при подозрении на утечку. Имя, метаданные, доступ к моделям и настройки бюджетов сохраняются. Agentgateway отслеживает использование бюджета по значению ключа, поэтому после ротации бюджеты начинаются с нуля.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
1. Откройте **LLM** > **Virtual API Keys** и нажмите **Edit key** для ключа Alice.
2. Замените значение ключа.
   * Если ключ начинается с `agw_sk_`, как сгенерированные интерфейсом ключи, нажмите **Regenerate**. Интерфейс создаёт новое значение `agw_sk_`.
   * Для собственного ключа, например `vk-alice-4f9c2a`, нажмите **Edit**. Замените значение в **Key value** новым, например `vk-alice-7c2e5b`.

   {{< reuse-image-light src="img/ui-llm-key-rotate.png" alt="Панель Edit virtual key для alice с новым значением в Key value, кнопкой Keep existing и параметром Store raw key" >}}
   {{< reuse-image-dark srcDark="img/ui-llm-key-rotate-dark.png" alt="Панель Edit virtual key для alice с новым значением в Key value, кнопкой Keep existing и параметром Store raw key" >}}

3. Необязательно: выберите **Store raw key** для сохранения значения вместо хеша. По умолчанию интерфейс сохраняет только хеш (`keyHash`). Хеширование доступно только по HTTPS или с `localhost`. При открытии по обычному HTTP с другого хоста, например `http://192.168.1.10:15000/ui`, **Store raw key** выбирается автоматически и не отключается.
4. Нажмите **Save key**. Если сохранён хеш, диалог **Copy your new API key** показывает новый ключ. Нажмите **Copy**, затем **Done**. Больше интерфейс ключ не покажет.
5. Передайте новый ключ Alice. Запросы со старым ключом теперь завершаются с `401`.
6. Необязательно: примеры бюджетов на этой странице используют исходный ключ Alice `vk-alice-4f9c2a`. Если на шаге 2 вы задали собственный ключ, для продолжения примеров отредактируйте ключ снова, нажмите **Edit** и замените значение на `vk-alice-4f9c2a`. Если выбрали **Regenerate**, используйте новый ключ `agw_sk_` вместо `vk-alice-4f9c2a`. В рабочей среде не используйте повторно ключ с возможной утечкой.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Замените значение `key` записи Alice в `llm.policies.apiKey.keys` и сохраните конфигурацию. Agentgateway перезагрузит файл без перезапуска.

   ```yaml
   keys:
   - key: vk-alice-7c2e5b
     metadata:
       user: alice
   - key: vk-bob-8d1e7b
     metadata:
       user: bob
   ```

2. Отправьте запрос со старым ключом Alice. Убедитесь, что agentgateway возвращает `401`.

   ```sh
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4000/v1/chat/completions \
     -H "Authorization: Bearer vk-alice-4f9c2a" \
     -H "Content-Type: application/json" \
     -d '{"model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}", "messages": [{"role": "user", "content": "Hello!"}]}'
   ```

   Пример вывода:

   ```
   401
   ```

3. Передайте новый ключ Alice.
4. Необязательно: примеры бюджетов используют исходный ключ Alice `vk-alice-4f9c2a`. Для продолжения примеров верните значение `vk-alice-4f9c2a`. В рабочей среде не используйте повторно ключ с возможной утечкой.
{{% /tab %}}
{{< /tabs >}}
{{< /version >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}
### Ротация ключа провайдера {#rotate-a-provider-key}

Замените учётные данные провайдера на хосте шлюза. Клиенты сохраняют свои виртуальные ключи.

1. Следуйте разделу [Ротация ключа провайдера]({{< link-hextra path="/documentation/llm/api-keys/#rotate" >}}), чтобы заменить учётные данные и отозвать старый ключ.
2. Отправьте запрос с существующим виртуальным ключом и убедитесь в успехе.
{{< /version >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}
### Владельцы ключей {#key-owners}

Agentgateway записывает владельца каждого виртуального ключа, созданного вошедшим пользователем. Это относится к ключам, созданным в интерфейсе на шлюзе{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}} или через профиль `agctl` с аутентификацией на этом шлюзе{{< /version >}}. Владелец — [вошедший пользователь]({{< link-hextra path="/documentation/setup/ui/secure-ui/#signed-in-user" >}}) запроса. Он сохраняется в поле метаданных `agentgateway.dev/owner` ключа. У ключа, созданного через административный интерфейс или в файле конфигурации, владельца нет.

{{< version include-if="1.6.x,1.7.x" >}}Следующий пример показывает метаданные ключа, созданного пользователем в веб-интерфейсе. Владельцем считается значение поля `sub` сеанса OIDC пользователя. Keycloak записывает в это поле UUID.{{< /version >}}{{< version exclude-if="1.5.x,1.6.x,1.7.x" >}}Следующий пример показывает метаданные ключа, созданного пользователем в веб-интерфейсе. Владельцем считается значение идентификатора вошедшего пользователя из запроса на создание ключа.{{< /version >}}

```yaml
llm:
  policies:
    apiKey:
      keys:
      - keyHash: sha256:84d589f2439e4d9ff4438aa840e63ffcbf231a87e7fef929f975d2bde03dc78c
        metadata:
          name: alice
          agentgateway.dev/id: 584c5773-fec2-4f63-b016-0382e47c8270
          agentgateway.dev/createdAt: 1792785908
          agentgateway.dev/owner: {{< version include-if="1.6.x,1.7.x" >}}1ed4bac1-9a81-4867-a81f-04cfc58bf0b2{{< /version >}}{{< version exclude-if="1.5.x,1.6.x,1.7.x" >}}alice@example.com{{< /version >}}
```

Поведение владельцев:

* **Владелец фиксирует создателя ключа.** Право редактировать и удалять ключи определяется политиками доступа к интерфейсу. О ролях, например группе управления ключами и группе только для просмотра, см. [Выбор прав пользователей]({{< link-hextra path="/documentation/setup/ui/secure-ui/#access-model" >}}).
* **Владелец остаётся с ключом.** При редактировании другим пользователем agentgateway сохраняет исходного владельца, поэтому происхождение ключа известно всегда.
{{< version include-if="1.6.x,1.7.x" >}}* **Журналы запросов и аналитика группируют использование по владельцу.** По умолчанию владелец становится значением `agentgateway.user` для каждого запроса с этим ключом. Поля метаданных ключа `user` и `name` имеют меньший приоритет. Журнал каждого запроса также сохраняет имя ключа в атрибуте `agw.api_key.name`. Это позволяет анализировать использование по ключам, например когда администратор создаёт по ключу на команду. Чтобы использовать другое значение идентификатора пользователя, задайте поле `config.standardAttributes.user`. Подробнее см. раздел [Выбор идентификатора пользователя]({{< link-hextra path="/documentation/setup/ui/secure-ui/#signed-in-user" >}}).{{< /version >}}{{< version exclude-if="1.5.x,1.6.x,1.7.x" >}}* **Журналы запросов и аналитика группируют использование по владельцу.** Если в запросе используется только виртуальный ключ, владелец становится значением `agentgateway.user`. Другие поля метаданных ключа имеют меньший приоритет. Журнал каждого запроса также сохраняет имя ключа в атрибуте `agw.api_key.name`. Это позволяет анализировать использование по ключам, например когда администратор создаёт по ключу на команду. Чтобы использовать другое значение идентификатора пользователя, задайте поле `config.standardAttributes.user`. Подробнее см. раздел [Выбор идентификатора пользователя]({{< link-hextra path="/documentation/setup/ui/secure-ui/#signed-in-user" >}}).{{< /version >}}
{{< /version >}}

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
## Настройка виртуальных ключей (agctl) {#agctl}

Генерируйте, ограничивайте, обновляйте и отзывайте виртуальные ключи из командной строки через `agctl standalone`. CLI также задаёт бюджеты в долларах или токенах и показывает использование бюджетов и расходы ключей. Сначала [установите agctl]({{< link-hextra path="/documentation/operations/agctl/" >}}).

### Шаг 1. Настройте шлюз {#agctl-configure}

1. Создайте отдельный файл конфигурации с базой данных и политикой ключей API, пока без ключей. База хранит использование бюджета каждого ключа и запросы LLM для аналитики. В режиме хранения `file` по умолчанию CLI записывает создаваемые ключи в этот файл.

   ```yaml
   cat <<'EOF' > config-agctl.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     database:
       url: sqlite://virtual-keys.db
   llm:
     policies:
       apiKey:
         mode: strict
         keys: []
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   EOF
   ```

   | Параметр | Описание |
   | -- | -- |
   | `config.database.url` | База данных использования бюджетов и журналов запросов. Обязательна для бюджета. Одного `config.logging.database.url` недостаточно. |
   | `apiKey.keys` | Ключи, определённые в файле. Начните с пустого списка и создайте ключи через CLI. |

2. Запустите agentgateway. Если он ещё работает с предыдущего раздела, сначала остановите его. Оставьте agentgateway работающим, а команды CLI выполняйте в другом терминале.

   ```sh
   agentgateway -f config-agctl.yaml
   ```

### Шаг 2. Создайте ключ {#agctl-create}

CLI показывает сгенерированный ключ один раз и сохраняет только его хеш SHA-256. Получить ключ позднее невозможно.

1. Создайте ключ `team-a` с доступом к моделям `gpt-4o` и суточным бюджетом токенов. Команда сохраняет ключ в переменной окружения `VIRTUAL_KEY`.

   ```sh
   VIRTUAL_KEY="$(agctl standalone keys create team-a \
     --model 'gpt-4o*' \
     --budget 1000tokens/24h \
     --budget-action block)"
   ```

   Пример вывода:

   ```text
   API key "team-a" created. Save it now; it cannot be shown again.
   ```

   Переменная `VIRTUAL_KEY` существует только в текущей оболочке. До закрытия терминала сохраните ключ в безопасном месте, например менеджере секретов, и передайте использующему его клиенту.

   | Флаг | Описание |
   | -- | -- |
   | `--model` | Имя модели или подстановочный шаблон, разрешённый ключу, например `gpt-4o*`. Повторите флаг для нескольких шаблонов. Без флага ключ может использовать любую модель. |
   | `--budget` | Сумма и окно бюджета, например `1000tokens/24h` или `10usd/24h`. Если окно опущено, используется `30d`. Повторите флаг для независимых бюджетов. CLI именует бюджет по единице и окну, например `tokens-24h`. Бюджет `usd` списывает запрос только при наличии цены его модели в [каталоге стоимости]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}). |
   | `--budget-action` | `block` отклоняет запросы после исчерпания бюджета. Значение по умолчанию `audit` записывает превышение, но пропускает запросы. |

2. Выведите список ключей. Столбец `KEY` показывает подсказку, а не полное значение.

   ```sh
   agctl standalone keys
   ```

   Пример вывода:

   ```text
   NAME    KEY             MODELS   BUDGETS          CREATED           ID
   team-a  agw_sk_...8mk2  gpt-4o*  1000 tokens/24h  2026-10-20 15:50  2672111b-2804-471c-8575-763e41c2d91c
   ```

Окна бюджетов выровнены по эпохе Unix, а не времени создания ключа. Подробнее о списании запросов см. [Бюджеты отдельных ключей]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/per-key/" >}}).

### Шаг 3. Проверьте ключ {#agctl-test}

1. Отправьте запрос к разрешённой ключу модели. Agentgateway передаёт запрос провайдеру и списывает число токенов ответа из бюджета ключа. Если сразу после создания ключа запрос возвращает `401`, повторите его: новые ключи попадают в обработку трафика асинхронно.

   ```sh
   curl -s http://localhost:4000/v1/chat/completions \
     -H "Authorization: Bearer $VIRTUAL_KEY" \
     -H 'Content-Type: application/json' \
     -d '{"model":"gpt-4o-mini","messages":[{"role":"user","content":"Hello!"}]}'
   ```

   Пример вывода:

   ```json
   {
     "model": "gpt-4o-mini",
     "choices": [{
       "message": {
         "role": "assistant",
         "content": "Hello! How can I help you today?"
       }
     }],
     "usage": {
       "prompt_tokens": 10,
       "completion_tokens": 9,
       "total_tokens": 19
     }
   }
   ```

2. Отправьте запрос к запрещённой ключу модели. Agentgateway отклоняет его со статусом `403` до обращения к провайдеру.

   ```sh
   curl -s http://localhost:4000/v1/chat/completions \
     -H "Authorization: Bearer $VIRTUAL_KEY" \
     -H 'Content-Type: application/json' \
     -d '{"model":"gpt-5","messages":[{"role":"user","content":"Hello!"}]}'
   ```

   Пример вывода:

   ```json
   {"error":{"message":"Model is not allowed for this API key","type":"invalid_request_error","code":"model_not_allowed"}}
   ```

### Шаг 4. Проверьте использование и расходы {#agctl-usage}

1. Проверьте использование бюджета ключа. Для бюджетов всех ключей не задавайте флаг `--key`.

   ```sh
   agctl standalone budgets --key team-a
   ```

   Пример вывода:

   ```text
   KEY     BUDGET      USED       LIMIT        REMAINING   RESETS            STATUS  ACTION
   team-a  tokens-24h  19 tokens  1000 tokens  981 tokens  2026-10-20 20:00  ok      block
   ```

   Столбец `RESETS` показывает конец текущего окна в местном времени. Команда сообщает только бюджеты отдельных ключей, а не корзины токенов `localRateLimit`.

2. Получите сводку запросов, токенов и стоимости по пользователям. Отклонённый запрос предыдущего шага учитывается как ошибка.

   ```sh
   agctl standalone analytics --by agentgateway.user --since 24h
   ```

   Пример вывода:

   ```text
   AGENTGATEWAY.USER  REQUESTS  ERRORS  TOKENS  COST       AVG TTFT  TOK/S  CACHE HIT
   team-a             2         1       19      $0.000007  -         -      0.0%
   ```

   Agentgateway связывает каждый запрос с [владельцем](#key-owners) ключа. Если владельца нет, agentgateway использует поле метаданных ключа `user`{{< version include-if="1.6.x,1.7.x" >}} или `name`{{< /version >}}. Другие варианты группировки см. в разделе [Аналитика через CLI]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/#cli" >}}).

3. Выведите сохранённые agentgateway запросы.

   ```sh
   agctl standalone logs --since 1h
   ```

   Пример вывода:

   ```text
   TIME                 STATUS  DURATION  PROVIDER  MODEL        TOKENS(IN/OUT)  COST       ID
   2026-10-20 15:50:34  200     1ms       openai    gpt-4o-mini  10/9            $0.000007  01a15add-9aa1-73ee-bc2a-b7fe5c9a70a6
   2026-10-20 15:50:34  403     0ms       -         -            -               -          01a15add-9aba-720e-a3dd-a11287a94806
   ```

   О фильтрах и деталях запросов см. [Просмотр журналов запросов LLM через agctl]({{< link-hextra path="/documentation/observability/access-logs/view/#cli" >}}).

### Шаг 5. Обновите ключ {#agctl-update}

Чтобы изменить метаданные, ограничения моделей или бюджеты без замены самого ключа, экспортируйте ключ, отредактируйте и примените снова. Обновление заменяет всё содержимое ключа: сохраняйте все нужные поля.

1. Экспортируйте ключ.

   ```sh
   agctl standalone get llm.apiKey team-a -o yaml --no-metadata > team-a.yaml
   ```

2. Отредактируйте `team-a.yaml`. Например, добавьте `group: engineering` в `value.metadata`. Сохраните верхнеуровневый `id`, поле `value.keyHash` и существующие метаданные. Не меняйте поля метаданных, начинающиеся с `agentgateway.dev/`. Для изменения бюджета отредактируйте его `value.budgets[].limit.amount`. Сохраните имя и окно бюджета, чтобы agentgateway сохранил счётчик использования.
3. Примените обновление.

   ```sh
   agctl standalone apply -f team-a.yaml
   ```

   Пример вывода:

   ```text
   llm.apiKey/2672111b-2804-471c-8575-763e41c2d91c applied
   ```

Ключ в `VIRTUAL_KEY` продолжает работать, поскольку хеш не изменился. У команды `keys create` нет флагов для других метаданных, например `user` или `group`. Добавляйте их этим способом обновления.

### Шаг 6. Отзовите ключ {#agctl-revoke}

1. Удалите ключ по имени. Если несколько ключей имеют одинаковое имя, используйте идентификатор из `agctl standalone keys`.

   ```sh
   agctl standalone delete llm.apiKey team-a
   ```

   Пример вывода:

   ```text
   llm.apiKey/team-a deleted
   ```

2. Повторите запрос [шага 3](#agctl-test). Agentgateway отклоняет его со статусом `401`. Запросы, уже выполнявшиеся при удалении ключа, могут завершиться.

   Пример вывода:

   ```text
   authentication failed
   ```

   Журналы agentgateway записывают причину `api key authentication failure: invalid credentials`.

Для ротации создайте заменяющий ключ с новым именем, обновите клиента и отзовите старый ключ.
{{< /version >}}

## Настройка бюджетов токенов {#configure-token-budgets}

Бюджеты токенов необязательны. Далее можно ограничить использование токенов всеми клиентами, а затем выделить бюджет каждому ключу. При добавлении политик сохраняйте существующие ключи, учётные данные провайдеров и ограничения моделей.

> [!WARNING]
> `localRateLimit` — ограничение **всего шлюза**, а не отдельного ключа. Оно задаёт один общий бюджет токенов для **всех** запросов и ключей API.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}} Чтобы выделить бюджет каждому виртуальному ключу, добавьте в правило поле `key`, как на [шаге 4](#per-key-budget).{{< /version >}}

### Как работает ограничение частоты {#how-rate-limiting-works}

Agentgateway проверяет ограничения по токенам в два этапа:

**На этапе запроса:**

{{< reuse "agw-docs/snippets/ratelimit-requesttime.md" >}}

**На этапе ответа:**

{{< reuse "agw-docs/snippets/ratelimit-responsetime.md" >}}

### Шаг 1. Добавьте бюджет токенов {#step-1-add-a-token-budget}

{{< tabs >}}
{{% tab name="Интерфейс" %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
1. Откройте **LLM** > **Policies**, например [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies), и нажмите плитку **Local rate limit**.
2. Выберите **Tokens** в **Limit type**.
3. Заполните остальные поля.
   1. **Fill interval**: `60s`
   2. **Max tokens**: `10`
   3. **Tokens per fill**: `1`
4. Нажмите **Save policy**.

Интерфейс записывает то же правило `localRateLimit`, что и вкладка **Файл конфигурации**.
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Шаги интерфейса в этом разделе требуют agentgateway 1.7 или новее. Используйте вкладку **Файл конфигурации**.
{{% /version %}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Добавьте `localRateLimit` в `llm.policies` файла `config.yaml`. Сохраните существующую политику `apiKey` и конфигурацию моделей.

```yaml
llm:
  policies:
    localRateLimit:
    - maxTokens: 10
      tokensPerFill: 1
      fillInterval: 60s
      type: tokens
```
{{% /tab %}}
{{< /tabs >}}

| Параметр | Описание |
| -- | -- |
| `localRateLimit` | Применяет ограничение по токенам ко всем входящим запросам LLM. |
| `maxTokens` | Максимальное число доступных токенов. |
| `tokensPerFill` | Число токенов, добавляемых при пополнении. |
| `fillInterval` | Число секунд между пополнениями корзины токенов. |
| `type` | Тип ограничения. `tokens` — по токенам, `requests` — по запросам. |

### Шаг 2. Проверьте ограничения частоты {#step-2-verify-rate-limits}

1. Запустите agentgateway с обновлённой конфигурацией.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}} Если политика сохранена через интерфейс, пропустите шаг: изменение применяется без перезапуска.{{< /version >}}
   ```sh
   agentgateway -f config.yaml
   ```

2. Отправьте промпт в LLM. При отправке число токенов будущего ответа неизвестно. Обязательно передайте виртуальный ключ в заголовке авторизации. Поскольку `tokenize: true` для модели не задан, число токенов промпта не оценивается. Поэтому промпт пропускается.

   > [!NOTE]
   > LLM обычно возвращает число токенов ответа в самом ответе. Agentgateway учитывает его в ограничении частоты.

   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H 'Content-Type: application/json' \
     -H 'Authorization: Bearer vk-alice-4f9c2a' \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [
         {
           "role": "user",
           "content": "Tell me a short story"
         }
       ]
     }'
   ```

   Пример вывода:
   ```json
   {
     "choices": [
       {
         "message": {
           "content": "Once upon a time, in a small village nestled between towering mountains...",
           "role": "assistant"
         },
         "finish_reason": "stop"
       }
     ],
     "usage": {
       "prompt_tokens": 12,
       "completion_tokens": 248,
       "total_tokens": 260
     }
   }
   ```

3. Повторите запрос. Теперь он ограничивается, поскольку токены первого запроса превысили бюджет.
   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H 'Content-Type: application/json' \
     -H 'Authorization: Bearer vk-alice-4f9c2a' \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [
         {
           "role": "user",
           "content": "Tell me a short story"
         }
       ]
     }'
   ```

   Пример вывода:
   ```
   rate limit exceeded
   ```

### Шаг 3. Включите оценку токенов на этапе запроса {#step-3-enable-request-time-token-estimation}

По умолчанию agentgateway не оценивает токены на этапе запроса. Чтобы отклонять запросы до обращения к LLM, задайте `tokenize: true` на модели.

Другие параметры описаны в разделе [Ограничения частоты]({{< link-hextra path="/documentation/configuration/resiliency/rate-limits/" >}}).

{{< tabs >}}
{{% tab name="Интерфейс" %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
1. Откройте **LLM** > **Models** и нажмите **Edit model** для модели `*`.
2. В форме нет поля `tokenize`. Нажмите значок **Raw** (`<>`) в заголовке панели и добавьте `tokenize: true` в `params`.
3. Нажмите **Save model**. Запрос немедленно отклоняется, если оценка числа токенов промпта превышает доступный бюджет.
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Шаги интерфейса в этом разделе требуют agentgateway 1.7 или новее. Используйте вкладку **Файл конфигурации**.
{{% /version %}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Добавьте `tokenize: true` в `params` модели в `config.yaml`. Сохраните учётные данные провайдера. Запрос немедленно отклоняется, если оценка числа токенов промпта превышает доступный бюджет.
   
   ```yaml
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
         tokenize: true
   ```
{{% /tab %}}
{{< /tabs >}}

Затем проверьте изменение.

1. Отправьте запрос с виртуальным ключом Bob: ключ Alice уже достиг ограничения на предыдущем шаге. Теперь запрос ограничивается, поскольку оценка токенов превышает бюджет.
   
   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H 'Content-Type: application/json' \
     -H 'Authorization: Bearer vk-bob-8d1e7b' \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [
         {
           "role": "user",
           "content": "Tell me a short story"
         }
       ]
     }'
   ```

   Пример вывода:
   ```
   rate limit exceeded
   ```

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}
### Шаг 4. Выделите каждому ключу отдельный бюджет {#per-key-budget}

Пока все виртуальные ключи используют один бюджет, самый активный ключ исчерпывает его для остальных. Для отдельных бюджетов добавьте поле `key` в правило ограничения. Поле `key` принимает выражение CEL, и каждое уникальное возвращаемое значение получает свою корзину токенов с лимитами этого правила. Используйте `apiKey.user` для чтения метаданных `user` аутентифицированного ключа.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
1. Откройте **LLM** > **Policies** и нажмите **Local rate limit**.
2. Форма редактирует правило без `key`. Нажмите **Raw** (`<>`) в заголовке панели и добавьте `key: apiKey.user` в правило.
3. Нажмите **Save policy**.
4. Удалите `tokenize: true` из модели `*`, чтобы сравнить результат с [шагом 1](#step-1-add-a-token-budget). Используйте редактор **Raw** модели, как на [шаге 3](#step-3-enable-request-time-token-estimation), и нажмите **Save model**.

Интерфейс применяет изменения без перезапуска.
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Шаги интерфейса в этом разделе требуют agentgateway 1.7 или новее. Используйте вкладку **Файл конфигурации**.
{{% /version %}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Добавьте `key: apiKey.user` в правило ограничения. Удалите `tokenize: true` из модели, чтобы сравнить результат с [шагом 1](#step-1-add-a-token-budget). Сохраните остальные настройки аутентификации и моделей.

   ```yaml
   llm:
     policies:
       localRateLimit:
       - maxTokens: 10
         tokensPerFill: 1
         fillInterval: 60s
         type: tokens
         key: apiKey.user
   ```

2. Перезапустите agentgateway с обновлённой конфигурацией.

   ```sh
   agentgateway -f config.yaml
   ```
{{% /tab %}}
{{< /tabs >}}

Проверьте, что у каждого ключа отдельный бюджет.

1. Отправьте промпт с ключом Alice. Запрос разрешён: правило с ключом начинает для Alice с полной корзины.

   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H 'Content-Type: application/json' \
     -H 'Authorization: Bearer vk-alice-4f9c2a' \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [
         {
           "role": "user",
           "content": "Tell me a short story"
         }
       ]
     }'
   ```

   Пример вывода:
   ```json
   {
     "choices": [
       {
         "message": {
           "content": "Once upon a time, in a small village nestled between towering mountains...",
           "role": "assistant"
         },
         "finish_reason": "stop"
       }
     ],
     "usage": {
       "prompt_tokens": 12,
       "completion_tokens": 248,
       "total_tokens": 260
     }
   }
   ```

2. Повторите запрос, чтобы исчерпать бюджет Alice. Токены первого ответа превышают корзину в 10 токенов, поэтому запрос ограничивается.

   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H 'Content-Type: application/json' \
     -H 'Authorization: Bearer vk-alice-4f9c2a' \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [
         {
           "role": "user",
           "content": "Tell me a short story"
         }
       ]
     }'
   ```

   Пример вывода:
   ```
   rate limit exceeded
   ```

3. Отправьте тот же запрос с ключом Bob. В отличие от [шага 3](#step-3-enable-request-time-token-estimation), где использование Alice блокировало Bob, запрос успешен: теперь у Bob собственная корзина, которую запросы Alice не расходуют.

   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H 'Content-Type: application/json' \
     -H 'Authorization: Bearer vk-bob-8d1e7b' \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [
         {
           "role": "user",
           "content": "Tell me a short story"
         }
       ]
     }'
   ```

   Пример вывода:
   ```json
   {
     "choices": [
       {
         "message": {
           "content": "Once upon a time, in a small village nestled between towering mountains...",
           "role": "assistant"
         },
         "finish_reason": "stop"
       }
     ],
     "usage": {
       "prompt_tokens": 12,
       "completion_tokens": 248,
       "total_tokens": 260
     }
   }
   ```

Перед использованием бюджета по ключу учитывайте следующее.

* **Ключи, которые невозможно вычислить**: запросы с пустым ключом или невычислимым выражением, например неаутентифицированный запрос при чтении `apiKey.user`, используют одну общую корзину. Пустой ключ не освобождает запрос от ограничения.
* **Количество и размещение корзин**: {{< reuse "agw-docs/snippets/ratelimit-key-buckets.md" >}} После удаления корзины виртуального ключа следующий запрос начинает с полной корзины. Для общего бюджета нескольких экземпляров используйте [удалённые ограничения частоты]({{< link-hextra path="/documentation/configuration/resiliency/rate-limits/#remote" >}}).

Подробнее, включая ключи по утверждениям JWT и запрошенной модели, см. [Ограничения по ключам]({{< link-hextra path="/documentation/configuration/resiliency/rate-limits/#per-key" >}}).
{{< /version >}}

## Мониторинг расходов по ключам {#monitor-per-key-spending}

Учёт использования необязателен и не требует бюджета токенов.

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}Интерфейс не может задать используемые здесь поля `config.metrics`, поэтому шаги выполняются только через файл конфигурации. Для просмотра расходов каждого ключа в интерфейсе используйте [панель стоимости]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/" >}}).{{< /version >}}

Agentgateway предоставляет использование токенов как метрики Prometheus на конечной точке статистики, по умолчанию на порту `15020` (не административном порту `15000`). Метрика `agentgateway_gen_ai_client_token_usage` — гистограмма числа токенов на запрос.

По умолчанию метрика разбивается по модели (`gen_ai_request_model`), типу токенов (`gen_ai_token_type`) и другим измерениям, но *не* по ключу. Для атрибуции каждому ключу добавьте метку, например `user_id`, читающую метаданные `user` аутентифицированного ключа, и запросите Prometheus.

> [!NOTE]
> Метрика использования токенов появляется только после *успешного* запроса, когда LLM возвращает число токенов. Отклонённые запросы, например `401` из-за недействительного ключа или `429` из-за ограничения частоты, не достигают LLM и не создают метрик использования токенов.

### Добавление метки метрик по ключу {#add-a-per-key-metric-label}

Добавьте метку по ключу, например для отслеживания метрик по идентификатору пользователя. Метка `user_id` имеет высокую кардинальность: каждое уникальное значение создаёт новый временной ряд, увеличивая потребление памяти и хранилища Prometheus. Для десятков или сотен ключей это допустимо, но в крупных системах избегайте неограниченных идентификаторов. По возможности используйте измерения с меньшим числом значений, например уровень или команду.

1. Добавьте в конфигурацию метку метрик `user_id`. Поле `add` сопоставляет имя метки с выражением CEL, вычисляемым для каждого запроса. Используйте `apiKey.user` для чтения метаданных `user` аутентифицированного ключа. Добавьте блок в `config.yaml`, сохранив существующие политики аутентификации и бюджетов.

   ```yaml
   config:
     metrics:
       fields:
         add:
           user_id: apiKey.user
   ```

   | Параметр | Описание |
   | -- | -- |
   | `config.metrics.fields.add` | Карта имён меток метрик и выражений CEL. Выражение вычисляется для каждого запроса, а результат добавляется к метрикам как метка Prometheus. |
   | `user_id: apiKey.user` | Добавляет метку `user_id` со значением метаданных `user` аутентифицированного ключа API. Если выражение не вычисляется, например при неаутентифицированном запросе, значение равно `unknown`. |

2. Перезапустите agentgateway и отправьте успешные запросы с каждым ключом, чтобы получить данные метрик. Предыдущий бюджет мал: увеличьте `maxTokens` или дождитесь пополнения корзины, чтобы запросы не отклонялись.

3. Убедитесь, что метка `user_id` добавлена к метрике использования токенов. Прочитайте конечную точку метрик и отфильтруйте сумму использования токенов.

   ```sh
   curl -s http://localhost:15020/metrics | grep gen_ai_client_token_usage_sum
   ```

   Каждый ряд теперь содержит метку `user_id`, соответствующую метаданным `user` использованного ключа. Например, после запросов с ключами Alice и Bob:

   ```
   agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="input",gen_ai_request_model="{{< reuse "agw-docs/snippets/openai-model.md" >}}",...,user_id="alice"} 21.0
   agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="output",gen_ai_request_model="{{< reuse "agw-docs/snippets/openai-model.md" >}}",...,user_id="alice"} 14.0
   agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="input",gen_ai_request_model="{{< reuse "agw-docs/snippets/openai-model.md" >}}",...,user_id="bob"} 9.0
   agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="output",gen_ai_request_model="{{< reuse "agw-docs/snippets/openai-model.md" >}}",...,user_id="bob"} 9.0
   ```

### Запросы через Prometheus {#query-with-prometheus}

Вывод curl на предыдущем шаге позволяет быстро проверить результат, но содержит только текст метрик Prometheus. Для агрегирования, например итогов во времени или оценки стоимости, используйте PromQL. Он выполняется в сервере Prometheus, собирающем метрики agentgateway. Напрямую отправить PromQL в `/metrics` нельзя, поэтому в автономном режиме нужен собственный Prometheus.

1. Создайте конфигурацию сбора метрик Prometheus с конечной точкой статистики agentgateway.

   ```yaml
   cat <<'EOF' > prometheus.yml
   global:
     scrape_interval: 5s

   scrape_configs:
   - job_name: agentgateway
     static_configs:
     - targets: ["host.docker.internal:15020"]
   EOF
   ```

   > [!NOTE]
   > При запуске Prometheus в Docker, как на следующем шаге, используйте `host.docker.internal:15020`. При запуске бинарного файла Prometheus прямо на машине используйте `localhost:15020`.

2. Запустите Prometheus с этой конфигурацией.

   ```sh
   docker run --rm -p 9090:9090 \
     -v "$(pwd)/prometheus.yml:/etc/prometheus/prometheus.yml" \
     prom/prometheus
   ```

3. Убедитесь, что Prometheus собирает метрики agentgateway. Откройте [http://localhost:9090/targets](http://localhost:9090/targets) и проверьте состояние **UP** цели `agentgateway`. Может потребоваться перезапуск контейнера или обновление страницы.

   {{< reuse-image-light src="img/prom-agw.png">}}
   {{< reuse-image-dark srcDark="img/prom-agw-dark.png">}}

4. Запросите использование токенов по ключам. Следующий запрос возвращает общее число токенов каждого виртуального ключа. Метрика имеет отдельный ряд для каждого типа токенов, поэтому выберите `input` и `output` в *одном* селекторе через `=~` и сложите их.
   
   {{< tabs >}}
   {{% tab name="Запрос"%}}
   ```promql
   sum by (user_id) (agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type=~"input|output"})
   ```
   {{% /tab %}}
   {{% tab name="Интерфейс Prometheus"%}}
   Откройте [браузер выражений Prometheus](http://localhost:9090/query?) и выполните запрос PromQL

   {{< reuse-image-light src="img/prom-agw-query.png">}}
   {{< reuse-image-dark srcDark="img/prom-agw-query-dark.png">}}

   {{% /tab %}}
   {{% tab name="curl"%}}
   ```sh
   curl -s http://localhost:9090/api/v1/query \
     --data-urlencode 'query=sum by (user_id) (agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type=~"input|output"})' \
     | jq .
   ```
   
   Пример вывода:
   ```json
   {
     "status": "success",
     "data": {
       "resultType": "vector",
       "result": [
         {
           "metric": {
             "user_id": "bob"
           },
           "value": [
             1783540709.896,
             "253"
           ]
         },
         {
           "metric": {
             "user_id": "alice"
           },
           "value": [
             1783540709.896,
             "262"
           ]
         }
       ]
     }
   }
   ```
   {{% /tab %}}
   {{< /tabs >}}

5. Оцените стоимость, умножив число токенов на цены провайдера. Входные и выходные токены обычно имеют разные цены: агрегируйте каждый тип отдельно и сложите результаты. Каждая `sum by (user_id)` убирает метку `gen_ai_token_type`, поэтому `+` сопоставляет по `user_id`.

   > [!NOTE]
   > Запросам с `rate()` или `increase()` на диапазоне, например `[24h]`, нужна история сбора такой же длины для осмысленных значений. При локальном тестировании запрашивайте исходные счётчики `_sum` или используйте короткий диапазон, например `[5m]`.
   > 
   > Запрос *оценивает* стоимость OpenAI GPT-3.5 по вашим ценам и числу токенов. О расчёте *фактической для запроса* стоимости в долларах по каталогу моделей см. [Стоимость моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}).

   {{< tabs >}}
   {{% tab name="Запрос"%}}

   ```promql
   # Estimated cost per key (assuming $0.50 per 1M input tokens, $1.50 per 1M output tokens)
   sum by (user_id) (agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="input"} / 1000000 * 0.50)
   +
   sum by (user_id) (agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="output"} / 1000000 * 1.50)
   ```
   {{% /tab %}}
   {{% tab name="Интерфейс Prometheus"%}}
   Откройте [браузер выражений Prometheus](http://localhost:9090/query?) и выполните запрос PromQL

   {{< reuse-image-light src="img/prom-agw-query-add.png">}}
   {{< reuse-image-dark srcDark="img/prom-agw-query-add-dark.png">}}

   {{% /tab %}}
   {{% tab name="curl"%}}
   ```sh
   curl -s http://localhost:9090/api/v1/query \
     --data-urlencode 'query=(sum by (user_id) (agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="input"} / 1000000 * 0.50))+(sum by (user_id) (agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="output"} / 1000000 * 1.50))' \
     | jq .
   ```
   
   Пример вывода:
   ```json
   {
     "status": "success",
     "data": {
       "resultType": "vector",
       "result": [
         {
           "metric": {
             "user_id": "bob"
           },
           "value": [
             1783541276.199,
             "0.0003675"
           ]
         },
         {
           "metric": {
             "user_id": "alice"
           },
           "value": [
             1783541276.199,
             "0.000381"
           ]
         }
       ]
     }
   }
   ```
   {{% /tab %}}
   {{< /tabs >}}
