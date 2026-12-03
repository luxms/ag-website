---
title: AWS Bedrock Guardrails
weight: 20
description: Применяйте AWS Bedrock Guardrails для фильтрации контента, нарушающего политики, в запросах и ответах LLM.
---

[AWS Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html) позволяют задавать политики контента в консоли AWS и применять их к трафику LLM через прокси agentgateway. Если запрос или ответ нарушает политику, agentgateway блокирует взаимодействие и возвращает ошибку.

AWS Bedrock Guardrails не зависят от модели и применимы к любой большой языковой модели (LLM), размещённой в AWS Bedrock, другом облаке, например Google или Azure, или в собственной инфраструктуре.

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Создайте защитную проверку в [консоли AWS](https://console.aws.amazon.com/bedrock/home#/guardrails) или через AWS CLI.
3. Получите идентификатор проверки командой `aws bedrock list-guardrails --region <aws-region>`.
4. Пройдите аутентификацию в AWS Bedrock через стандартные [источники аутентификации AWS](https://docs.aws.amazon.com/sdkref/latest/guide/creds-config-files.html). Убедитесь, что у вас есть права вызова Bedrock Guardrails API и модели Amazon Nova Lite (`amazon.nova-lite-v1:0`) в регионе `us-west-2`.

## Настройка Bedrock Guardrails {#configure-bedrock-guardrails}

Настройте поле `guardrails` в `llm.models[]` конфигурации agentgateway. Проверки можно применять к этапу запроса `request`, ответа `response` или обоим.

> [!NOTE]
> Проверка запроса по умолчанию читает системный промпт, обычный текст сообщений и результаты вызовов инструментов. Чтобы также читать аргументы вызовов инструментов или передавать на проверку только часть запроса, задайте поле `scope`. Например, `scope: [toolOutput]` проверяет только результаты вызовов инструментов, которые запрос возвращает модели. Допустимые значения и ограничения см. в разделе [«Область проверки»]({{< link-hextra path="/documentation/llm/prompt-guards/overview/#scope" >}}).

```yaml
cat <<'EOF' > config.yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models:
  - name: "*"
    provider: bedrock
    params:
      model: amazon.nova-lite-v1:0
      awsRegion: us-west-2
    guardrails:
      request:
      - bedrockGuardrails:
          guardrailIdentifier: <your-guardrail-id>
          guardrailVersion: DRAFT
          region: us-west-2
          policies:
            backendAuth:
              aws: {}
      response:
      - bedrockGuardrails:
          guardrailIdentifier: <your-guardrail-id>
          guardrailVersion: DRAFT
          region: us-west-2
          policies:
            backendAuth:
              aws: {}
EOF
```

| Параметр | Описание |
| -- | -- |
| `action` | Применять ли результат проверки. Используйте `reject` для блокировки отмеченного контента или `audit` для записи результата и передачи контента без изменений. По умолчанию — `reject`. Подробнее см. [Режим аудита](../overview/#audit). |
| `guardrailIdentifier` | Идентификатор проверки Bedrock. Получите его командой `aws bedrock list-guardrails`. |
| `guardrailVersion` | Версия проверки. Используйте `DRAFT` при разработке или конкретный номер версии в промышленной среде. |
| `region` | Регион AWS, в котором настроена проверка, например `us-west-2`. |
| `policies.backendAuth.aws` | Конфигурация аутентификации AWS. Agentgateway использует учётные данные окружения, например переменные окружения или профиль экземпляра.  |

При блокировке запроса или ответа клиент получает статус `403` по умолчанию, а тело содержит сообщение блокировки, настроенное для проверки в AWS. Если Bedrock не возвращает сообщение, тело равно `The request was rejected due to inappropriate content`. Для собственного тела задайте `rejection.body` проверки как строку YAML или список байтов. Если заданы только `rejection.status` или `rejection.headers`, статус и заголовки меняются, но тело остаётся сообщением Bedrock.
