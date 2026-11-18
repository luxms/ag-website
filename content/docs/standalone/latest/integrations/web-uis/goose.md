---
title: Goose
description: Направляйте трафик LLM Goose через agentgateway, чтобы управлять вызовами моделей и инструментов автономного агента.
---

[Goose](https://github.com/aaif-goose/goose) — локальный ИИ-агент с открытым исходным кодом от Block, который сочетает рассуждения LLM с выполнением инструментов через Model Context Protocol (MCP). Направляя вызовы LLM Goose через agentgateway, вы получаете единое место для применения ограничений частоты, сбора журналов аудита и смены провайдеров без перенастройки агента.

## Что вы получите {#what-you-get}

- Единая OpenAI-совместимая конечная точка, к которой Goose может обращаться через своего провайдера `openai`, независимо от вышестоящей модели.
- Ключи API хранятся в agentgateway, а не вставляются в файл конфигурации Goose.
- Метрики и журналы доступа для каждого вызова LLM, выполняемого агентом.

## Архитектура {#architecture}

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│      Goose      │────▶│   agentgateway  │────▶│  LLM provider   │
│      (CLI)      │     │   (port 3000)   │     │ (OpenAI, etc.)  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Установите Goose по [руководству по установке Goose](https://goose-docs.ai/docs/getting-started/installation/).
3. Подготовьте ключ API провайдера LLM, например [ключ API OpenAI](https://platform.openai.com/api-keys).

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

### Шаг 3: Направьте Goose на agentgateway {#step-3-point-goose-at-agentgateway}

Goose читает настройки провайдера из переменных среды или `~/.config/goose/config.yaml`. Настройте Goose на использование провайдера OpenAI с agentgateway в качестве хоста.

```sh
export GOOSE_PROVIDER=openai
export GOOSE_MODEL=gpt-4o
export OPENAI_HOST=http://localhost:3000
export OPENAI_API_KEY=placeholder
```

В следующей таблице описаны переменные среды:

| Переменная | Описание |
|---|---|
| `GOOSE_PROVIDER` | Провайдер LLM, используемый Goose. Задайте `openai`, чтобы Goose использовал OpenAI-совместимый API. |
| `GOOSE_MODEL` | Используемая модель. Значение обязательно — Goose не запустится без настроенной модели. |
| `OPENAI_HOST` | Базовый URL прокси agentgateway. |
| `OPENAI_API_KEY` | Для запуска Goose требуется непустое значение, но оно не используется при вызове OpenAI — настоящий ключ хранит agentgateway. |

Эквивалентный `~/.config/goose/config.yaml`:

```yaml
GOOSE_PROVIDER: openai
GOOSE_MODEL: gpt-4o
OPENAI_HOST: http://localhost:3000
```

### Шаг 4: Запустите Goose {#step-4-run-goose}

Начните интерактивную сессию:

```sh
goose session
```

Или отправьте однократный промпт для проверки подключения:

```sh
goose run --text "say hello"
```

Следите за журналами agentgateway, пока Goose выполняет вызовы LLM. Должна появиться запись о пересылке запроса в конечную точку OpenAI с настроенной моделью:

```
info  request gateway=default/default listener=llm route=internal/model:* endpoint=api.openai.com:443 http.method=POST http.path=/v1/chat/completions http.status=200 protocol=llm gen_ai.operation.name=chat gen_ai.provider.name=openai gen_ai.request.model=gpt-4o gen_ai.usage.input_tokens=4419 gen_ai.usage.output_tokens=10 duration=2195ms
```

{{% /steps %}}

## Следующие шаги {#next-steps}

Goose также может использовать серверы MCP как инструменты. Чтобы проксировать вызовы инструментов MCP через agentgateway и управлять ими, см. руководства по настройке MCP.

{{< cards >}}
  {{< card path="/documentation/quickstart/mcp/" title="Быстрый старт с MCP" subtitle="Разместите agentgateway перед сервером MCP." >}}
  {{< card path="/documentation/llm/cost-controls/virtual-keys/" title="Управление виртуальными ключами" subtitle="Применяйте ограничения частоты к трафику LLM и инструментов." >}}
  {{< card path="/documentation/llm/observability/" title="Наблюдаемость LLM" subtitle="Метрики, трассировки и журналы доступа." >}}
{{< /cards >}}
