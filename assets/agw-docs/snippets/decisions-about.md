[OpenAI Decisions API](https://developers.openai.com/api/reference/resources/decisions) (`/v1/decisions`) передаёт модели список вопросов о входных данных. Каждый вопрос относится к одному из трёх типов.

- Предикат возвращает вероятность того, что утверждение истинно.
- Выбор определяет один вариант из заданного списка и возвращает вероятность каждого варианта.
- Оценка относит входные данные к одному из заданных уровней и возвращает вероятность каждого уровня.

Некоторые провайдеры используют другой API для таких запросов. [TypeSafe SystemOne API](https://docs.typesafe.ai/api/system-one) (`/v1/systemone`) поддерживает те же три типа вопросов, но использует другую структуру запросов и ответов. Например, SystemOne передаёт входные данные в поле `state` и хранит вопросы по именам. OpenAI Decisions API использует поле `input` и список вопросов. TypeSafe принимает только формат SystemOne API, поэтому клиенту OpenAI Decisions API необходимо преобразовать запрос.

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" %}}
Gemini предоставляет третий API — Gemini Decisions API (`/v1beta/decisions`). Его формат отличается от OpenAI Decisions API. Провайдер Gemini принимает только формат Gemini Decisions API и отклоняет запросы OpenAI Decisions API и SystemOne API.

{{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} преобразует запросы и ответы всех трёх API. Клиент может отправить запрос в формате Decisions или SystemOne. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} преобразует запрос в формат API провайдера LLM, а ответ — в формат клиента.
{{% /version %}}

{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" %}}
{{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} преобразует запросы и ответы обоих API. Клиент может отправить запрос в формате Decisions или SystemOne. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} преобразует запрос в формат API провайдера LLM, а ответ — в формат клиента.
{{% /version %}}
