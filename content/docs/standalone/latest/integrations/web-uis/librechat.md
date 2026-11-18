---
title: LibreChat
description: Разместите agentgateway перед LibreChat, чтобы централизовать учётные данные LLM, аудит и ограничения частоты.
---

[LibreChat](https://github.com/LibreChat-AI/LibreChat) — многопользовательский интерфейс чата с открытым исходным кодом, поддерживающий множество провайдеров LLM. Настройка LibreChat с единой пользовательской OpenAI-совместимой конечной точкой, направленной на agentgateway, позволяет хранить ключи провайдеров на сервере и применять общие политики ко всем чатам.

## Что вы получите {#what-you-get}

- LibreChat видит одну конечную точку, а agentgateway маршрутизирует запросы к фактической вышестоящей модели.
- Ключи API хранятся в agentgateway, а не в каждом экземпляре LibreChat.
- Метрики, трассировки и журналы аудита для каждого запроса к разным провайдерам.

## Архитектура {#architecture}

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│    LibreChat    │────▶│   agentgateway  │────▶│  LLM provider   │
│   (port 3080)   │     │   (port 3000)   │     │ (OpenAI, etc.)  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Подготовьте ключ API провайдера LLM, например [ключ API OpenAI](https://platform.openai.com/api-keys).
3. Настройте [LibreChat](https://www.librechat.ai/docs/local) с помощью Docker Compose и MongoDB.

## Шаги {#steps}

{{% steps %}}

### Шаг 1: Настройте agentgateway {#step-1-configure-agentgateway}

Agentgateway можно настроить в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
{{< reuse "agw-docs/standalone/llm/clients/ui-openai-port-3000.md" >}}

Agentgateway уже работает с новой конфигурацией, поэтому пропустите шаг 2.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Создайте `config.yaml`:

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  port: 3000
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```
{{% /tab %}}
{{< /tabs >}}

### Шаг 2: Запустите agentgateway {#step-2-start-agentgateway}

```sh
export OPENAI_API_KEY='<your-api-key>'
agentgateway -f config.yaml
```

### Шаг 3: Добавьте agentgateway как пользовательскую конечную точку в LibreChat {#step-3-add-agentgateway-as-a-custom-endpoint-in-librechat}

Возможность [пользовательских конечных точек](https://www.librechat.ai/docs/configuration/librechat_yaml/object_structure/custom_endpoint) LibreChat позволяет добавить любой OpenAI-совместимый бэкенд. Измените `librechat.yaml`:

```yaml
version: 1.2.1
cache: true

endpoints:
  custom:
    - name: "agentgateway"
      apiKey: "placeholder"
      baseURL: "http://localhost:3000/v1"
      models:
        default: ["gpt-4o", "gpt-4o-mini"]
        fetch: false
      titleConvo: true
      titleModel: "gpt-4o-mini"
      modelDisplayLabel: "agentgateway"
```

`apiKey` должен быть задан, но он не используется для вызова вышестоящего провайдера — настоящий ключ хранится в agentgateway. Задайте любое непустое значение или ключ, который клиенты LibreChat должны предъявлять (и который проверяется на шлюзе).

Задайте `fetch: false` и перечислите модели чата в `models.default`. Для модели с подстановочным знаком (`*`) `/v1/models` возвращает все модели каталога для данного провайдера. Список может включать модели эмбеддингов и изображений, не поддерживающие чат.

> [!NOTE]
> Если LibreChat работает в Docker, а agentgateway — на хост-машине, замените `localhost` на `host.docker.internal`:
>
> ```yaml
> baseURL: "http://host.docker.internal:3000/v1"
> ```

### Шаг 4: Включите регистрацию и перезапустите LibreChat {#step-4-enable-registration-and-restart-librechat}

По умолчанию LibreChat отключает регистрацию новых пользователей. Добавьте `ALLOW_REGISTRATION=true` в файл `.env` LibreChat, чтобы создать учётную запись:

```sh
ALLOW_REGISTRATION=true
```

Перезапустите стек LibreChat, чтобы он подхватил обновлённые `librechat.yaml` и `.env`. В веб-интерфейсе выберите **agentgateway** в переключателе конечных точек и начните разговор. Проверьте в журналах agentgateway, что запрос был проксирован к вышестоящему серверу. Должна появиться запись, похожая на следующую:

```
info  request gateway=default/default listener=llm route=internal/model:* endpoint=api.openai.com:443 http.method=POST http.path=/v1/chat/completions http.status=200 protocol=llm gen_ai.operation.name=chat gen_ai.provider.name=openai gen_ai.request.model=gpt-4o gen_ai.usage.input_tokens=4419 gen_ai.usage.output_tokens=10 duration=2195ms
```

{{% /steps %}}

## Следующие шаги {#next-steps}

{{< cards >}}
  {{< card path="/documentation/llm/cost-controls/virtual-keys/" title="Управление виртуальными ключами" subtitle="Применяйте ограничения частоты и бюджеты токенов для разных провайдеров." >}}
  {{< card path="/documentation/llm/observability/" title="Наблюдаемость LLM" subtitle="Метрики, трассировки и журналы доступа для каждого вызова LLM." >}}
  {{< card path="/integrations/llm/providers/" title="Провайдеры LLM" subtitle="Добавляйте других провайдеров за той же конечной точкой." >}}
{{< /cards >}}
