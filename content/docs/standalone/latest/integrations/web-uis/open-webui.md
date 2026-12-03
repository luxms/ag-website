---
title: Open WebUI
description: Разместите agentgateway перед Open WebUI, чтобы централизовать аутентификацию, аудит и ограничения частоты трафика LLM.
---

[Open WebUI](https://github.com/open-webui/open-webui) — самостоятельно размещаемый интерфейс в стиле ChatGPT, поддерживающий любой OpenAI-совместимый бэкенд. Направляя Open WebUI на agentgateway вместо прямого обращения к провайдеру LLM, вы храните ключи API на сервере и получаете единое место для применения политик и сбора журналов аудита каждого чата.

## Что вы получите {#what-you-get}

- Единая OpenAI-совместимая конечная точка перед одним или несколькими вышестоящими провайдерами (OpenAI, Anthropic, Gemini, xAI и другими).
- Ключи API хранятся в agentgateway и не раскрываются браузеру или файлу `.env` Open WebUI.
- Метрики, трассировки и журналы доступа для каждого вызова LLM из интерфейса чата.

## Архитектура {#architecture}

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Open WebUI    │────▶│   agentgateway  │────▶│  LLM provider   │
│   (port 8080)   │     │   (port 3000)   │     │ (OpenAI, etc.)  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}) или подготовьте образ контейнера.
2. Получите ключ API своего провайдера LLM, например [ключ API OpenAI](https://platform.openai.com/api-keys).
3. Установите [Docker](https://docs.docker.com/get-docker/) для запуска Open WebUI.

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
Создайте `config.yaml`, который предоставляет OpenAI-совместимую конечную точку на порту 3000 и пересылает запросы в OpenAI.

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

Для других провайдеров см. [руководство по провайдерам LLM]({{< link-hextra path="/integrations/llm/providers/" >}}).
{{% /tab %}}
{{< /tabs >}}

### Шаг 2: Запустите agentgateway {#step-2-start-agentgateway}

```sh
export OPENAI_API_KEY='<your-api-key>'
agentgateway -f config.yaml
```

Пример вывода:

```
info  state_manager  loaded config from File("config.yaml")
info  app            serving UI at http://localhost:15000/ui
info  proxy::gateway started bind  bind="bind/3000"
```

### Шаг 3: Запустите Open WebUI с обращением к agentgateway {#step-3-run-open-webui-pointing-at-agentgateway}

Запустите Open WebUI, задав `OPENAI_API_BASE_URL` равным конечной точке agentgateway. Используйте `host.docker.internal`, чтобы контейнер мог обращаться к agentgateway на хост-машине.

```sh
docker run -d \
  -p 3080:8080 \
  -e OPENAI_API_BASE_URL=http://host.docker.internal:3000/v1 \
  -e OPENAI_API_KEY=placeholder \
  --add-host=host.docker.internal:host-gateway \
  --name open-webui \
  ghcr.io/open-webui/open-webui:main
```

В следующей таблице описаны переменные среды:

| Переменная | Описание |
|---|---|
| `OPENAI_API_BASE_URL` | Базовый URL прокси agentgateway. |
| `OPENAI_API_KEY` | Требуется Open WebUI, но не используется для вызова вышестоящего провайдера; настоящий ключ хранится в agentgateway. Задайте любое непустое значение. |

### Шаг 4: Отправьте сообщение из Open WebUI {#step-4-send-a-chat-from-open-webui}

1. Откройте [http://localhost:3080](http://localhost:3080) и создайте начальную учётную запись администратора.
2. Откройте новый чат. Список моделей заполняется из ответа `/v1/models` agentgateway.
3. Отправьте сообщение. Запрос поступает в agentgateway, который пересылает его в OpenAI.

### Шаг 5: Убедитесь, что запрос дошёл до agentgateway {#step-5-verify-the-request-reached-agentgateway}

Следите за журналами agentgateway при отправке сообщений в чат или откройте [веб-интерфейс agentgateway](http://localhost:15000/ui) для просмотра текущего трафика. Должна появиться запись, похожая на следующую:

```
info  request gateway=default/default listener=llm route=internal/model:* endpoint=api.openai.com:443 http.method=POST http.path=/v1/chat/completions http.status=200 protocol=llm gen_ai.operation.name=chat gen_ai.provider.name=openai gen_ai.request.model=gpt-4o gen_ai.usage.input_tokens=4419 gen_ai.usage.output_tokens=10 duration=2195ms
```

{{% /steps %}}

## Запуск обоих компонентов с Docker Compose {#run-both-with-docker-compose}

Чтобы запустить agentgateway и Open WebUI вместе, используйте следующий `docker-compose.yml`. Разместите рядом с ним свой `config.yaml`.

```yaml
services:
  agentgateway:
    image: {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/standalone/image-tag-default.md" >}}
    ports:
      - "3000:3000"
      - "15000:15000"
    volumes:
      - ./config.yaml:/config.yaml:ro
    command: ["-f", "/config.yaml"]
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}

  open-webui:
    image: ghcr.io/open-webui/open-webui:main
    ports:
      - "3080:8080"
    environment:
      - OPENAI_API_BASE_URL=http://agentgateway:3000/v1
      - OPENAI_API_KEY=placeholder
    depends_on:
      - agentgateway
    volumes:
      - open-webui:/app/backend/data

volumes:
  open-webui:
```

## Следующие шаги {#next-steps}

Добавьте политики и средства наблюдаемости к базовой настройке.

{{< cards >}}
  {{< card path="/documentation/llm/cost-controls/virtual-keys/" title="Управление виртуальными ключами" subtitle="Применяйте ограничения частоты и бюджеты токенов к трафику LLM." >}}
  {{< card path="/documentation/llm/observability/" title="Наблюдаемость LLM" subtitle="Метрики, трассировки и журналы доступа для каждого вызова LLM." >}}
  {{< card path="/integrations/llm/providers/" title="Провайдеры LLM" subtitle="Настройте дополнительных провайдеров." >}}
{{< /cards >}}
