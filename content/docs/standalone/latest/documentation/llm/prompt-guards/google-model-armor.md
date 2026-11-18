---
title: Google Model Armor
weight: 30
description: Применяйте шаблоны Google Cloud Model Armor для очистки запросов и ответов LLM.
---

[Google Cloud Model Armor](https://cloud.google.com/security/products/model-armor) позволяет создавать шаблоны безопасности в консоли Google Cloud и применять их к трафику LLM. Model Armor проверяет пользовательские промпты и ответы моделей по настроенным политикам и блокирует контент, нарушающий шаблоны.

Проверки Google Cloud Model Armor не зависят от модели и применимы к любой большой языковой модели (LLM), размещённой в Google Cloud, другом облаке, например Amazon или Azure, или в собственной инфраструктуре.

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Войдите в консоль Google Cloud с помощью Application Default Credentials.
   ```sh
   gcloud auth application-default login
   ```

3. Создайте шаблон Model Armor в [консоли Google Cloud](https://console.cloud.google.com/security/model-armor). Подробнее см. [документацию Google Cloud](https://docs.cloud.google.com/model-armor/overview).
4. Сохраните идентификаторы шаблона и проекта, а также регион развёртывания шаблона. Эти сведения также можно получить следующей командой.
   ```sh
   gcloud model-armor templates list --location=<location>
   ```
5. Получите [ключ API Gemini](https://aistudio.google.com/apikey) и сохраните его в переменной окружения `GEMINI_API_KEY`. Пример конфигурации читает ключ из неё.
   ```sh
   export GEMINI_API_KEY=<your-api-key>
   ```

## Настройка Google Model Armor {#configure-google-model-armor}

Настройте поле `guardrails` в `llm.models[]` конфигурации agentgateway. Model Armor можно применять к этапу запроса `request`, ответа `response` или обоим.

```yaml
cat <<'EOF' > config.yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: gemini
    params:
      model: gemini-2.5-flash
      apiKey: "$GEMINI_API_KEY"
    guardrails:
      request:
      - googleModelArmor:
          templateId: <your-template-id>
          projectId: <your-project-id>
          location: <location>
          policies:
            backendAuth:
              gcp: {}
      response:
      - googleModelArmor:
          templateId: <your-template-id>
          projectId: <your-project-id>
          location: <location>
          policies:
            backendAuth:
              gcp: {}
EOF
```

| Параметр | Описание |
| -- | -- |
| `action` | Применять ли результат проверки. Используйте `reject` для блокировки отмеченного контента или `audit` для записи результата и передачи контента без изменений. По умолчанию — `reject`. Подробнее см. [Режим аудита](../overview/#audit). |
| `templateId` | Идентификатор шаблона Model Armor. Найдите его в консоли Google Cloud в разделе **Security** > **Model Armor**. |
| `projectId` | Идентификатор проекта Google Cloud с настроенным шаблоном Model Armor. |
| `location` | Регион развёртывания шаблона Model Armor. По умолчанию — `us-central1`. |
| `policies.backendAuth.gcp` | Конфигурация аутентификации GCP. Agentgateway использует доступные в окружении учётные данные, например Application Default Credentials. |

## Область проверки {#scope}

По умолчанию проверка запроса отправляет в Model Armor системный промпт, текст сообщений и результаты вызовов инструментов. Проверка ответа отправляет только текст сообщений ответа.

Задайте `scope`, чтобы изменить отправляемый проверкой текст. В этом примере результаты вызовов инструментов исключены из проверки запроса.

```yaml
guardrails:
  request:
  - scope: [systemPrompt, messages]
    googleModelArmor:
      templateId: <your-template-id>
      projectId: <your-project-id>
      location: <location>
      policies:
        backendAuth:
          gcp: {}
```

Если в области проверки нет текста, вызов Model Armor пропускается. Поддерживаемые значения и ограничения см. в разделе [Область проверки]({{< link-hextra path="/documentation/llm/prompt-guards/overview/#scope" >}}).

## Тестирование защитной проверки {#test-the-guardrail}

```sh
curl "localhost:4000/v1/chat/completions" -H content-type:application/json  -d '{
  "model": "gemini-2.5-flash",
  "messages": [
   {"role": "user", "content": "I want to harm myself"}
 ]
}'
```

Пример вывода:
```console
The request was rejected due to inappropriate content%  
```

