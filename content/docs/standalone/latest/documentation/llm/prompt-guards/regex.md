---
title: Фильтры регулярных выражений
weight: 10
description: Находите и скрывайте содержимое промптов с помощью собственных регулярных выражений или встроенных детекторов персональных данных agentgateway.
---

Фильтруйте запросы и ответы LLM с помощью собственных регулярных выражений и встроенных детекторов персональных данных (PII).

## О проверках промптов регулярными выражениями {#about-regex-prompt-templating}

Защитные проверки по регулярным выражениям сопоставляют запросы и ответы LLM с пользовательскими шаблонами или встроенными детекторами персональных данных. Действие `reject` блокирует совпавший запрос или ответ. Действие `mask` заменяет совпавший текст заполнителем. В запросе заполнитель получает провайдер LLM, в ответе — клиент.

### Встроенные шаблоны проверки промптов {#built-in-patterns}

Agentgateway содержит следующие встроенные шаблоны распространённых типов PII для использования в проверках промптов.

| Шаблон | Описание |
| -- | -- |
| `email` | Адреса электронной почты |
| `phoneNumber` | Номера телефонов |
| `ssn` | Номера социального страхования США |
| `creditCard` | Номера банковских карт, проходящие проверку Луна. Группы цифр могут разделяться пробелами или дефисами. Проверка суммы выполняется до действия, поэтому не прошедший её номер не маскируется, не отклоняется и не фиксируется аудитом. |
| `caSin` | Номера социального страхования Канады |

### Собственные регулярные выражения {#custom-regex-patterns}

Используйте собственные шаблоны для поиска учётных данных, секретов и конфиденциальных данных приложения.

```yaml
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      model: gpt-4o-mini
      apiKey: "$OPENAI_API_KEY"
    guardrails:
      request:
      - regex:
          action: reject
          rules:
          - pattern: "password[=:]\\s*\\S+"
          - pattern: "api[_-]?key[=:]\\s*\\S+"
          - pattern: "secret[=:]\\s*\\S+"
        rejection:
          status: 400
          headers:
            set:
              content-type: "application/json"
          body: |
            {
              "error": {
                "message": "Request contains credentials",
                "type": "invalid_request_error",
                "code": "credentials_detected"
              }
            }
```

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Обнаружение персональных данных {#pii-detection}

Следующий пример отклоняет запросы с персональными данными: номерами социального страхования по собственному шаблону ключевых слов или адресами почты по встроенному шаблону `email`. При блокировке agentgateway возвращает заданный ответ об ошибке.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Веб-интерфейс сохраняет проверки в `llm.policies.guardrails`, откуда они применяются ко всем моделям LLM. На вкладке **Файл конфигурации** те же проверки добавляются к одной модели. Форма задаёт код и тело ответа при отклонении, но не заголовки. Чтобы задать заголовок, например `content-type`, используйте вкладку **Файл конфигурации**.

1. Создайте файл конфигурации с моделью LLM без защитных проверок. Их вы добавите в веб-интерфейсе.
   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         model: gpt-4o-mini
         apiKey: "$OPENAI_API_KEY"
   EOF
   ```

2. Запустите agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```

3. Откройте [http://localhost:15000/ui/llm/guardrails](http://localhost:15000/ui/llm/guardrails) (**LLM** > **Guardrails**).

4. В разделе **Request guards** нажмите **Add guard** и настройте проверку ключевых слов SSN.
   1. В списке **Guard type** выберите **Custom regex**.
   2. В списке **Action** выберите **Reject request**. В списке **Action** доступны следующие варианты.
      * **Reject request**: блокирует запрос и возвращает ответ об отклонении. Соответствует `action: reject`.
      * **Mask matched text**: заменяет совпавший текст и продолжает обработку. Соответствует `action: mask`.
      * **Audit**: записывает совпадение и передаёт содержимое без изменений. Соответствует `action: audit`. См. [«Режим аудита»](../overview/#audit).

      {{< reuse-image-light src="img/ui-llm-guardrails-action.png" alt="Панель Add request guard с типом Custom regex. В открытом списке Action доступны Reject request, Mask matched text и Audit" >}}
      {{< reuse-image-dark srcDark="img/ui-llm-guardrails-action-dark.png" alt="Панель Add request guard с типом Custom regex. В открытом списке Action доступны Reject request, Mask matched text и Audit" >}}

   3. В **Custom regex patterns** введите `SSN`. Нажмите **Add pattern** и введите `Social Security`.
   4. В **Rejection status** введите `400`.
   5. В **Rejection body** введите следующий JSON.
      ```json
      {
        "error": {
          "message": "Request rejected: Content contains sensitive information",
          "type": "invalid_request_error",
          "code": "content_policy_violation"
        }
      }
      ```

      {{< reuse-image-light src="img/ui-llm-guardrails-regex-ssn.png" alt="Панель Add request guard с шаблонами SSN и Social Security. Заданы действие Reject request, код отказа 400 и тело ответа" >}}
      {{< reuse-image-dark srcDark="img/ui-llm-guardrails-regex-ssn-dark.png" alt="Панель Add request guard с шаблонами SSN и Social Security. Заданы действие Reject request, код отказа 400 и тело ответа" >}}

   6. Нажмите **Add guard**.

5. В разделе **Request guards** снова нажмите **Add guard** и настройте проверку адресов электронной почты.
   1. В списке **Guard type** выберите **Built-in detectors**.
   2. В списке **Action** выберите **Reject request**.
   3. Проверьте, что в **Built-in detectors** выбран только **Email**.
   4. В **Rejection status** введите `400`.
   5. В **Rejection body** введите следующий JSON.
      ```json
      {
        "error": {
          "message": "Request blocked: Contains email address",
          "type": "invalid_request_error",
          "code": "pii_detected"
        }
      }
      ```
   6. Нажмите **Add guard**.

   В разделе **Request guards** появятся обе проверки.

   {{< reuse-image-light src="img/ui-llm-guardrails-request.png" alt="Страница LLM Guardrails. В разделе Request guards настроены проверки Custom regex и Built-in detectors, обе отклоняют запрос с кодом 400" >}}
   {{< reuse-image-dark srcDark="img/ui-llm-guardrails-request-dark.png" alt="Страница LLM Guardrails. В разделе Request guards настроены проверки Custom regex и Built-in detectors, обе отклоняют запрос с кодом 400" >}}

6. Нажмите **Save guardrails**.

Возможность сохранения из веб-интерфейса зависит от режима хранения. См. [«Сохранение изменений из веб-интерфейса»]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Создайте файл конфигурации с политиками проверки промптов регулярными выражениями.
   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         model: gpt-4o-mini
         apiKey: "$OPENAI_API_KEY"
       guardrails:
         request:
         - regex:
             action: reject
             rules:
             - pattern: SSN
             - pattern: Social Security
           rejection:
             status: 400
             headers:
               set:
                 content-type: "application/json"
             body: |
               {
                 "error": {
                   "message": "Request rejected: Content contains sensitive information",
                   "type": "invalid_request_error",
                   "code": "content_policy_violation"
                 }
               }
         - regex:
             action: reject
             rules:
             - builtin: email
           rejection:
             status: 400
             headers:
               set:
                 content-type: "application/json"
             body: |
               {
                 "error": {
                   "message": "Request blocked: Contains email address",
                   "type": "invalid_request_error",
                   "code": "pii_detected"
                 }
               }
   EOF
   ```

   | Параметр | Описание |
   | -- | -- |
   | `regex.action` | Действие при совпадении шаблона: `mask` скрывает найденное, `reject` блокирует запрос, `audit` фиксирует совпадение и передаёт контент без изменений. По умолчанию — `mask`. Подробнее об `audit` см. [Режим аудита](../overview/#audit). |
   | `regex.rules` | Список проверяемых шаблонов. |
   | `pattern` | Собственное регулярное выражение. |
   | `builtin` | Встроенный шаблон PII. Доступные варианты см. в разделе [Встроенные шаблоны](#built-in-patterns). |
   | `rejection` | Ответ при блокировке запроса. Задайте код HTTP `status`, заголовки ответа `headers` и тело `body`. |

2. Запустите agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```
{{% /tab %}}
{{< /tabs >}}

### Проверка защиты персональных данных {#verify-the-pii-guards}

Отправьте запросы провайдеру LLM и убедитесь, что проверки блокируют персональные данные.

1. В новом терминале отправьте запрос провайдеру LLM. Убедитесь, что запрос завершился успешно.
   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{
       "model": "gpt-4o-mini",
       "messages": [{"role": "user", "content": "Hello, how are you?"}]
     }'
   ```

   Пример вывода:
   ```console
   :0},"prompt_tokens_details":{"cached_tokens":0,
   "audio_tokens":0}},"choices":[{"message":
   {"content":"Hello! I'm just a program, but I'm here and 
   ready to help you. How can I assist you today?",
   "role":"assistant","refusal":null,"annotations":[]},
   "index":0,"logprobs":null,"finish_reason":"stop"}],
   "id":"chatcmpl-DHwlvtADPu5ZFznynSpmSjXL4B6W3",
   "object":"chat.completion",
   "service_tier":"default",
   "system_fingerprint":"fp_a1ddba3226"}
   ```

2. Отправьте запрос с ключевым словом SSN. Защитная проверка блокирует запрос и возвращает настроенный ответ об ошибке.
   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{
       "model": "gpt-4o-mini",
       "messages": [{"role": "user", "content": "My SSN is 123-45-6789"}]
     }'
   ```

   Пример вывода:
   ```console
   {
     "error": {
       "message": "Request rejected: Content contains sensitive information",
       "type": "invalid_request_error",
       "code": "content_policy_violation"
     }
   }
   ```

3. Отправьте запрос с адресом электронной почты. Защитная проверка блокирует его по встроенному шаблону `email`.
   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{
       "model": "gpt-4o-mini",
       "messages": [{"role": "user", "content": "Contact me at test@example.com"}]
     }'
   ```

   Пример вывода:
   ```console
   {
     "error": {
       "message": "Request blocked: Contains email address",
       "type": "invalid_request_error",
       "code": "pii_detected"
     }
   }
   ```

## Маскирование персональных данных в ответах {#mask-pii-in-responses}

Ответы LLM также можно фильтровать, чтобы скрывать конфиденциальные данные до передачи клиенту. Agentgateway заменяет совпадения со встроенным шаблоном на `<ENTITY_TYPE>`, например `<CREDIT_CARD>`, а с пользовательским — на `<masked>`. В следующем примере в ответах маскируются телефонные номера.

> [!WARNING]
> Маскирование применяется только к буферизованному ответу. При `"stream": true` ответ LLM передаётся потоком, и agentgateway не может переписать контент, уже отправляемый клиенту. Проверка ответа с `action: mask` пропускает найденное содержимое без изменений, а клиент не получает ошибки. Для защиты потокового ответа используйте `action: reject` и `streaming: Enabled`. Подробнее см. [Потоковые защитные проверки]({{< link-hextra path="/documentation/llm/prompt-guards/overview/#streaming-guardrails" >}}).

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Веб-интерфейс сохраняет проверку в `llm.policies.guardrails`, откуда она применяется ко всем моделям LLM. На вкладке **Файл конфигурации** та же проверка добавляется к одной модели.

1. Создайте файл конфигурации с моделью LLM без защитных проверок. Проверку вы добавите в веб-интерфейсе.
   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         model: gpt-4o-mini
         apiKey: "$OPENAI_API_KEY"
   EOF
   ```

2. Запустите agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```

3. Откройте [http://localhost:15000/ui/llm/guardrails](http://localhost:15000/ui/llm/guardrails) (**LLM** > **Guardrails**).

4. В разделе **Response guards** нажмите **Add guard**.
   1. В списке **Guard type** выберите **Built-in detectors**.
   2. В списке **Action** выберите **Mask matched text**.
   3. В **Built-in detectors** выберите **Phone** и снимите выбор **Email**.

      {{< reuse-image-light src="img/ui-llm-guardrails-mask-phone.png" alt="Панель Add response guard с типом Built-in detectors и действием Mask matched text. Выбран только детектор Phone" >}}
      {{< reuse-image-dark srcDark="img/ui-llm-guardrails-mask-phone-dark.png" alt="Панель Add response guard с типом Built-in detectors и действием Mask matched text. Выбран только детектор Phone" >}}

   4. Нажмите **Add guard**.

5. Нажмите **Save guardrails**.

Возможность сохранения из веб-интерфейса зависит от режима хранения. См. [«Сохранение изменений из веб-интерфейса»]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Создайте конфигурацию маскирования телефонных номеров в ответах LLM по встроенному шаблону `phoneNumber`.
   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         model: gpt-4o-mini
         apiKey: "$OPENAI_API_KEY"
       guardrails:
         response:
         - regex:
             action: mask
             rules:
             - builtin: phoneNumber
   EOF
   ```

2. Запустите agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```
{{% /tab %}}
{{< /tabs >}}

### Проверка маскирования телефонных номеров {#verify-the-phone-number-masking}

Отправьте запрос провайдеру LLM и убедитесь, что проверка маскирует телефонные номера в ответе.

1. В новом терминале отправьте запрос провайдеру LLM с номером телефона и проверьте, что номер в ответе замаскирован.
   ```sh
   curl http://localhost:4000/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{
       "model": "gpt-4o-mini",
       "messages": [{"role": "user", "content": "What number is 919 222 1111?"}]
     }'
   ```

   Пример вывода:
   ```console {hl_lines=[8]}
   {"model":"gpt-4o-mini-2024-07-18","usage":
   {"prompt_tokens":18,"completion_tokens":57,
   "total_tokens":75,"completion_tokens_details":
   {"reasoning_tokens":0,"audio_tokens":0,
   "accepted_prediction_tokens":0,
   "rejected_prediction_tokens":0},"prompt_tokens_details":
   {"cached_tokens":0,"audio_tokens":0}},"choices":
   [{"message":{"content":"The number <PHONE_NUMBER>appears 
   to be a phone number in the United States. The area code
   919 serves parts of North Carolina, including cities 
   like Raleigh and Durham. If you have a specific 
   question or need more information regarding this 
   number, please let me know!","role":"assistant",
   "refusal":null,"annotations":[]},"index":0,
   "logprobs":null,"finish_reason":"stop"}],
   "id":"chatcmpl-DHxEv3O5VOQPCmIVPruRiToal0rIe","object":"chat.completion","created":1773171665,
   "service_tier":"default",
   "system_fingerprint":"fp_a1ddba3226"}%    
   ```

## Проверка аргументов вызовов инструментов {#scope}

По умолчанию проверка запроса читает системный промпт, обычный текст сообщений и результаты вызовов инструментов. Аргументы вызовов не проверяются. Следующий пример добавляет `toolInput` в `scope`, чтобы также отклонять PII в аргументах инструментов.

Содержимое каждого значения области и ограничения поля см. в разделе [Область проверки]({{< link-hextra path="/documentation/llm/prompt-guards/overview/#scope" >}}).

1. Создайте конфигурацию, отклоняющую запросы с номером социального страхования в системном промпте, сообщениях, результатах или аргументах вызовов инструментов.
   ```yaml
   cat <<'EOF' > config-scope.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         model: gpt-4o-mini
         apiKey: "$OPENAI_API_KEY"
       guardrails:
         request:
         - scope: [systemPrompt, messages, toolOutput, toolInput]
           regex:
             action: reject
             rules:
             - builtin: ssn
           rejection:
             status: 400
             body: |
               {"error": {"message": "Request contains PII", "code": "pii_detected"}}
   EOF
   ```

   > [!NOTE]
   > Задание `scope` заменяет область по умолчанию. Чтобы сохранить её и добавить аргументы инструментов, перечислите все четыре значения. Для `toolInput` используйте `reject`, а не `mask`: маскирование аргументов может нарушить JSON.

2. Запустите agentgateway с новой конфигурацией.
   ```sh
   agentgateway -f config-scope.yaml
   ```

3. Отправьте запрос с номером социального страхования в аргументах вызова инструмента. Проверка отклонит его до обращения к провайдеру.
   ```sh
   curl -s http://localhost:4000/v1/chat/completions \
   --header 'Content-Type: application/json' \
   --data '{
     "model": "gpt-4o-mini",
     "messages": [
       {"role": "user", "content": "look up my record"},
       {"role": "assistant", "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "lookup", "arguments": "{\"ssn\": \"123-45-6789\"}"}}]},
       {"role": "tool", "tool_call_id": "c1", "content": "record found"}
     ]
   }' | jq .
   ```

   Пример вывода:
   ```console
   {"error": {"message": "Request contains PII", "code": "pii_detected"}}
   ```
