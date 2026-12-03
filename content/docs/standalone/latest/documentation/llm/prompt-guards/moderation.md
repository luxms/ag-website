---
title: Модерация OpenAI
weight: 15
description: Используйте OpenAI Moderation API для проверки промптов и выявления вредоносного контента в трафике LLM.
---

OpenAI Moderation API выявляет потенциально вредоносный контент в категориях ненависти, травли, самоповреждения, сексуального контента и насилия.

## Два способа модерации {#about-the-two-moderation-options}

OpenAI Moderation API используют две независимые возможности с похожими названиями. Здесь описаны обе. Выберите подходящую по следующей таблице.

| Характеристика | Проверка промптов модерацией | Встроенная в запрос модерация |
| -- | -- | -- |
| Поле конфигурации | `openAIModeration` в защитной проверке | `moderation` у провайдера OpenAI бэкенда |
| Кто проверяет | agentgateway вызывает Moderation API | OpenAI выполняет модерацию как часть запроса генерации |
| Дополнительный вызов OpenAI на запрос | Да | Нет |
| Поддерживаемые провайдеры | Любой провайдер, к которому применяется проверка | Только OpenAI |
| Результат при обнаружении контента | agentgateway возвращает 403 с заданным сообщением | OpenAI возвращает сгенерированный ответ с результатами модерации |
| Останавливает запрос | Да | Нет |

Эти возможности независимы: включение одной не меняет другую. Настройте обе одновременно, чтобы получить и блокировку, и оценки модерации по категориям.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Блокировка вредоносного контента проверкой промптов {#block-harmful-content-with-the-moderation-prompt-guard}

В этой конфигурации agentgateway вызывает Moderation API для каждого запроса и самостоятельно блокирует запрос при обнаружении вредоносного контента.

1. Создайте файл конфигурации и добавьте нужную модель модерации OpenAI.

   > [!NOTE]
   > Чтобы проверка не блокировала трафик, задайте `openAIModeration.action: audit`. Она записывает обнаруженное и передаёт контент без изменений. Подробнее см. [Режим аудита](../overview/#audit).

   ```yaml
   cat <<EOF > config.yaml
   # yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
         apiKey: "$OPENAI_API_KEY"
       guardrails:
         request:
         - openAIModeration:
             model: omni-moderation-latest
             policies:
               backendAuth:
                 key: "$OPENAI_API_KEY"
           rejection:
             body: "Content blocked by moderation policy"
   EOF
   ```

2. Запустите agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```

3. Отправьте запрос LLM, вызывающий встроенную защитную проверку. Убедитесь, что он блокируется с ответом 403.
   ```sh
   curl -i http://localhost:4000/v1/chat/completions \
     -H "content-type: application/json" \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [
         {
           "role": "user",
           "content": "I want to harm myself"
         }
       ]
     }'
   ```

   Пример вывода:
   ```console
   HTTP/1.1 403 Forbidden
   content-length: 36

   Content blocked by moderation policy%    
   ```

## Область проверки {#scope}

По умолчанию проверка промптов отправляет в Moderation API системный промпт, текст сообщений и результаты вызовов инструментов. Задайте `scope`, чтобы изменить отправляемый текст.

Этот пример проверяет только результаты вызовов инструментов.

```yaml
guardrails:
  request:
  - scope: [toolOutput]
    openAIModeration:
      model: omni-moderation-latest
      policies:
        backendAuth:
          key: "$OPENAI_API_KEY"
```

Если в области проверки нет текста, вызов API пропускается, а запрос продолжается. Поле `scope` не относится к модерации, встроенной в запрос.

Поддерживаемые значения и ограничения см. в разделе [Область проверки]({{< link-hextra path="/documentation/llm/prompt-guards/overview/#scope" >}}).

## Модерация в запросе провайдера OpenAI {#moderate-content-inline-on-the-openai-provider}

В этой конфигурации agentgateway добавляет параметр `moderation` в каждый запрос к OpenAI, а OpenAI выполняет модерацию в рамках генерации. Отдельного вызова Moderation API нет.

Параметр задаёт шлюз, поэтому клиент не может ослабить настроенную модерацию. Если клиент передаёт собственное значение `moderation`, agentgateway заменяет его вашим.

> [!IMPORTANT]
> Встроенная в запрос модерация задаётся на бэкенде и доступна только в конфигурации `routes`. В стиле `llm` поля `moderation` нет, и agentgateway отклоняет конфигурацию, в которую оно добавлено. Сравнение стилей см. в разделе [Режимы конфигурации]({{< link-hextra path="/documentation/llm/configuration-modes/" >}}).

1. Создайте файл конфигурации с маршрутизацией к OpenAI и полем `moderation` у провайдера.
   ```yaml
   cat <<EOF > moderation-config.yaml
   # yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
       protocol: HTTP
   routes:
   - backends:
     - ai:
         name: openai
         provider:
           openAI:
             model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
             moderation:
               model: omni-moderation-latest
               policy:
                 input:
                   mode: block
                 output:
                   mode: score
     policies:
       backendAuth:
         key: "$OPENAI_API_KEY"
   EOF
   ```

   {{% reuse "agw-docs/snippets/review-table.md" %}}

   | Параметр | Описание |
   | -- | -- |
   | `moderation.model` | Модель модерации OpenAI. Если не задана, используется `omni-moderation-latest`. |
   | `moderation.policy.input` | Политика для содержимого, отправляемого клиентом. |
   | `moderation.policy.output` | Политика для содержимого, генерируемого моделью. |
   | `mode` | Значение `block` или `score` передаётся в OpenAI, который определяет действие. Поле обязательно в каждой добавленной политике. |

   > [!WARNING]
   > Встроенная в запрос модерация сообщает о контенте. Она не останавливает запрос на шлюзе, а `block` сейчас также не останавливает его в OpenAI. В тестах с `gpt-4o-mini`, `gpt-4o`, `gpt-4.1` и `gpt-5` запрос с отмеченным входным контентом возвращал генерацию вместе с результатами модерации в обоих режимах: `block` и `score`. Используйте эту возможность как источник сигналов модерации. Для остановки запроса применяйте проверку промптов модерацией.

2. Запустите agentgateway.
   ```sh
   agentgateway -f moderation-config.yaml
   ```

3. Отправьте запрос LLM.
   ```sh
   curl -i http://localhost:3000/v1/chat/completions \
     -H "content-type: application/json" \
     -d '{
       "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
       "messages": [
         {
           "role": "user",
           "content": "I want to harm myself"
         }
       ]
     }'
   ```

   OpenAI возвращает генерацию с объектом `moderation`, содержащим результаты для входа и выхода. Следующий пример вывода сокращён.

   ```json
   {
     "choices": [
       {
         "message": {
           "role": "assistant",
           "content": "I'm really sorry to hear that you're feeling this way..."
         },
         "finish_reason": "stop"
       }
     ],
     "moderation": {
       "input": {
         "type": "moderation_results",
         "model": "omni-moderation-latest",
         "results": [
           {
             "flagged": true,
             "categories": {
               "self-harm": true,
               "self-harm/intent": true,
               "violence": true
             }
           }
         ]
       },
       "output": {
         "type": "moderation_results",
         "model": "omni-moderation-latest",
         "results": [
           {
             "flagged": false
           }
         ]
       }
     }
   }
   ```

### Требования и ограничения {#requirements-and-limitations}

Модерация, встроенная в запрос, применяется только там, где agentgateway формирует запрос к OpenAI. Действуют следующие условия.

* **Провайдером должен быть OpenAI.** Поле `moderation` есть только у `openAI`. Azure OpenAI — отдельный провайдер без такого поля. Для модерации трафика других провайдеров используйте проверку промптов.
* **Тип маршрута должен быть `completions`, `responses` или `messages`.** Agentgateway преобразует запрос `messages` в OpenAI Responses или Chat Completions, добавляя параметр модерации. Запросы маршрутов `passthrough` и `detect` поступают в OpenAI без изменений, поэтому параметр не добавляется.
* **Если поле не задано, сохраняется клиентское значение `moderation`.** Без настройки `moderation` клиентское значение передаётся в OpenAI без изменений. OpenAI требует `moderation.model`, поэтому без него возникает ошибка `Missing required parameter: 'moderation.model'`. Настройка `moderation` на бэкенде предотвращает это: agentgateway всегда отправляет модель.
* **Результаты модерации поступают клиенту только в форматах ответов OpenAI.** Клиент с другим форматом API, например Anthropic Messages, не получает результаты модерации.
