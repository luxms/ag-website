1. Задайте ключ API в терминале, в котором будете запускать agentgateway.

   ```sh
   export META_API_KEY='<your-api-key>'
   ```

2. Создайте файл `config.yaml` со следующей конфигурацией.

   ```sh
   cat > config.yaml <<'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "meta/*"
       provider: meta
       params:
         apiKey: "$META_API_KEY"
         # Optional: use this upstream model for every matching request.
         # model: muse-spark-1.3
         # Optional: override the default provider URL.
         # baseUrl: https://api.meta.ai/v1
       transformation:
         model: llmRequest.model.stripPrefix("meta/")
   EOF
   ```

   | Параметр | Описание |
   |---------|-------------|
   | `name` | Имя модели для сопоставления с входящими запросами. Шаблон `meta/*` соответствует любому имени с префиксом `meta/`. |
   | `provider` | Преднастройка провайдера. Укажите `meta`. |
   | `params.apiKey` | Ваш ключ Meta Model API. Используйте `$META_API_KEY`, чтобы читать ключ из окружения. |
   | `params.model` | Необязательно. Модель провайдера для всех соответствующих запросов. Не задавайте поле, чтобы использовать модель из запроса. |
   | `params.baseUrl` | Необязательно. Переопределяет URL провайдера. По умолчанию используется `https://api.meta.ai/v1`. |
   | `transformation.model` | Удаляет префикс `meta/` из имени модели перед отправкой запроса, чтобы провайдер получил собственное имя модели. |

3. Проверьте конфигурацию.

   ```sh
   agentgateway -f config.yaml --validate-only
   ```

   Пример вывода:

   ```text
   Configuration is valid!
   ```

4. Запустите agentgateway.

   ```sh
   agentgateway -f config.yaml
   ```
