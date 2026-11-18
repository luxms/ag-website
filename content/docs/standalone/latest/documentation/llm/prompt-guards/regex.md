---
title: Фильтры регулярных выражений
weight: 10
description: Находите и скрывайте содержимое промптов с помощью собственных регулярных выражений или встроенных детекторов персональных данных agentgateway.
---

Фильтруйте запросы и ответы LLM с помощью собственных регулярных выражений и встроенных детекторов персональных данных (PII).

## О проверках промптов регулярными выражениями {#about-regex-prompt-templating}

Проверки промптов на основе регулярных выражений анализируют запросы и ответы LLM по вашим шаблонам или встроенным детекторам PII. Действие `reject` блокирует запросы с совпадениями, а `mask` скрывает конфиденциальные данные ответов до их передачи клиенту.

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

3. В новом терминале отправьте запрос провайдеру LLM и убедитесь, что он успешен.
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

4. Отправьте запрос с ключевым словом SSN. Проверка промптов блокирует его и возвращает заданный ответ об ошибке.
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

5. Отправьте ещё один запрос с адресом электронной почты. Проверка блокирует его по встроенному шаблону `email`.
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

Также можно фильтровать ответы LLM, скрывая конфиденциальные данные до передачи клиенту. Найденные по встроенным шаблонам данные agentgateway заменяет на `<ENTITY_TYPE>`, например `<CREDIT_CARD>`, а по собственным — на `<masked>`. Следующий пример маскирует номера банковских карт в ответах.

> [!WARNING]
> Маскирование применяется только к буферизованному ответу. При `"stream": true` ответ LLM передаётся потоком, и agentgateway не может переписать контент, уже отправляемый клиенту. Проверка ответа с `action: mask` пропускает найденное содержимое без изменений, а клиент не получает ошибки. Для защиты потокового ответа используйте `action: reject` и `streaming: Enabled`. Подробнее см. [Потоковые защитные проверки]({{< link-hextra path="/documentation/llm/prompt-guards/overview/#streaming-guardrails" >}}).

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

3. В новом терминале отправьте провайдеру LLM запрос с номером телефона и убедитесь, что в ответе он замаскирован.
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
