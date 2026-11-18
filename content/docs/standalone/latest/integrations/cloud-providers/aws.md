---
title: AWS
weight: 10
description: Запустите agentgateway в AWS и обращайтесь к Amazon Bedrock с ролью IAM вместо ключа API.
aliases:
  - ../platforms/aws/
---

Запустите agentgateway в Amazon ECS или Amazon EKS и обращайтесь к [Amazon Bedrock]({{< link-hextra path="/integrations/llm/providers/bedrock/" >}}) с ролью IAM, которую AWS уже предоставляет контейнеру. Ключ API не попадает в файл конфигурации.

## Аутентификация с ролью IAM {#authenticate-with-an-iam-role}

В ECS и EKS AWS предоставляет контейнеру учётные данные через роль задачи или сервисную учётную запись пода. Agentgateway подписывает запросы Bedrock с помощью SigV4, используя эти учётные данные среды. Чтобы использовать их, задайте `auth.aws` пустым объектом.

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: "*"
    provider: bedrock
    params:
      awsRegion: us-east-1
    auth:
      aws: {}
```

Изучите следующую таблицу, чтобы понять эту конфигурацию.

| Настройка | Описание |
|---------|-------------|
| `name` | Имя модели для сопоставления во входящих запросах. Используйте `*` для сопоставления с любым именем модели. |
| `provider` | Провайдер LLM; для Amazon Bedrock задайте `bedrock`. |
| `params.awsRegion` | Регион AWS, в который отправляются запросы Bedrock. |
| `auth.aws` | Аутентификация AWS. Пустой объект использует учётные данные, уже предоставляемые средой, например роль задачи ECS, профиль экземпляра EC2 или переменные среды `AWS_*`. |

Полный список настроек Bedrock, включая сквозную передачу и подсчёт токенов, см. в разделе [Amazon Bedrock]({{< link-hextra path="/integrations/llm/providers/bedrock/" >}}).

## Запуск в Amazon ECS {#run-on-amazon-ecs}

Запустите agentgateway как сервис ECS на Fargate или EC2. Контейнеру нужны три вещи: образ, файл конфигурации и роль задачи.

Следующее определение задачи монтирует файловую систему EFS в `/config` и указывает agentgateway файл на ней. Замените идентификатор файловой системы, ARN ролей и регион собственными значениями.

```json
{
  "family": "agentgateway",
  "networkMode": "awsvpc",
  "taskRoleArn": "arn:aws:iam::123456789012:role/agentgateway-task",
  "executionRoleArn": "arn:aws:iam::123456789012:role/ecsTaskExecutionRole",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "volumes": [
    {
      "name": "config",
      "efsVolumeConfiguration": {
        "fileSystemId": "fs-0123456789abcdef0",
        "transitEncryption": "ENABLED"
      }
    }
  ],
  "containerDefinitions": [
    {
      "name": "agentgateway",
      "image": "cr.agentgateway.dev/agentgateway:{{< reuse "agw-docs/versions/image-tag.md" >}}",
      "command": ["-f", "/config/config.yaml"],
      "portMappings": [
        {"containerPort": 4000, "protocol": "tcp"}
      ],
      "mountPoints": [
        {"sourceVolume": "config", "containerPath": "/config"}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/agentgateway",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "agentgateway"
        }
      }
    }
  ]
}
```

Обратите внимание на следующие сведения.

* **Порт 4000 обслуживает трафик LLM.** Если файл конфигурации не определяет шлюз, неявный шлюз `default` обслуживает трафик LLM на порту `4000`, а трафик MCP — на порту `3000`. Опубликуйте порт для того трафика, который вы маршрутизируете. Подробнее см. [Режимы конфигурации]({{< link-hextra path="/documentation/llm/configuration-modes/" >}}).
* **Роль задачи служит учётными данными.** Поскольку `auth.aws` использует учётные данные среды, именно `taskRoleArn` позволяет agentgateway вызывать Bedrock. Ключ API не нужен ни в определении задачи, ни в файле конфигурации.
* **Зафиксируйте тег образа.** Пример фиксирует тег для этой версии документации вместо использования `latest`, чтобы новый выпуск не менял работающий прокси без вашего участия.

> [!IMPORTANT]
> Не публикуйте административный адрес задачи ECS. Административный адрес не имеет аутентификации, а сервис ECS обычно доступен через балансировщик нагрузки. Для доступа к веб-интерфейсу обслуживайте его на шлюзе, где можно прикрепить политику аутентификации. Подробнее см. [Обслуживание веб-интерфейса на шлюзе]({{< link-hextra path="/documentation/setup/ui/gateway-ui/" >}}).

Если том EFS смонтирован только для чтения или файл конфигурации встроен в ваш образ, задайте `config.storage.mode` равным `readOnly`, чтобы попытки записи из веб-интерфейса завершались понятным сообщением, а не ошибкой файловой системы. Подробнее см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).

## Запуск в Amazon EKS {#run-on-amazon-eks}

С точки зрения agentgateway EKS — обычный дистрибутив Kubernetes. Доступны два варианта.

* Запустите автономный agentgateway как Deployment с помощью [Helm-чарта]({{< link-hextra path="/documentation/setup/install/helm/" >}}). Привяжите роль IAM к сервисной учётной записи пода через IAM Roles for Service Accounts (IRSA) или EKS Pod Identity; та же конфигурация `auth.aws: {}` будет работать.
* Запустите [управляющий компонент Kubernetes]({{< link-hextra path="/documentation/setup/install/kubernetes/" >}}), который управляет прокси agentgateway с помощью пользовательских ресурсов Kubernetes и Kubernetes Gateway API.

{{< cards >}}
  {{< card link="https://agentgateway.dev/docs/kubernetes/" title="Документация по режиму Kubernetes" icon="external-link" >}}
{{< /cards >}}

## Разрешения IAM {#iam-permissions}

Прикрепите политику, подобную следующей, к роли задачи или роли IRSA. Ограничьте значения `Resource` моделями и секретами, которые вы действительно используете.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "arn:aws:bedrock:*:*:model/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "secretsmanager:GetSecretValue"
      ],
      "Resource": "arn:aws:secretsmanager:*:*:secret:llm-*"
    }
  ]
}
```

Блок `secretsmanager` нужен только в том случае, если вы также маршрутизируете запросы к провайдеру вне AWS и храните его ключ API в Secrets Manager.

## Сервисы AWS {#aws-services}

| Сервис | Применение |
|-------------|---------|
| [Amazon Bedrock]({{< link-hextra path="/integrations/llm/providers/bedrock/" >}}) | Claude, Llama и другие базовые модели, доступные через роль задачи |
| [AWS Secrets Manager](https://aws.amazon.com/secrets-manager/) | Хранение ключей API провайдеров вне AWS |
| AWS Application Load Balancer | Балансировка нагрузки и завершение TLS перед портом шлюза |
| Amazon CloudWatch | Приём журналов контейнера, настроенных через `awslogs` |
| AWS X-Ray | Сбор трассировок через коллектор [OpenTelemetry]({{< link-hextra path="/documentation/observability/traces/configs/otel/" >}}) |

## Следующие шаги {#next-steps}

* [Amazon Bedrock]({{< link-hextra path="/integrations/llm/providers/bedrock/" >}}) — полный справочник провайдера.
* [Настройте веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/" >}}), чтобы обслуживать его на шлюзе.
* [Выберите место хранения конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}) перед монтированием файла только для чтения.
