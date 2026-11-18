---
title: Chatbot UI
description: Разместите agentgateway перед Chatbot UI, чтобы хранить ключи API на сервере и вести аудит каждого чата.
---

[Chatbot UI](https://github.com/mckaywrigley/chatbot-ui) — интерфейс с открытым исходным кодом в стиле ChatGPT, созданный Маккеем Ригли. Он использует API OpenAI Chat Completions, поэтому его можно направить на agentgateway вместо прямого обращения к OpenAI, чтобы централизовать учётные данные, применять политики и собирать журналы аудита.

## Что вы получите {#what-you-get}

- Пользователи браузера больше не хранят ключ API OpenAI — его хранит agentgateway.
- Единое место для применения [ограничений частоты]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}) и сбора [данных наблюдаемости]({{< link-hextra path="/documentation/llm/observability/" >}}).
- Тот же шлюз позднее сможет обслуживать дополнительных провайдеров без изменения Chatbot UI.

## Архитектура {#architecture}

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Chatbot UI    │────▶│   agentgateway  │────▶│     OpenAI      │
│   (port 3000)   │     │   (port 3001)   │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Перед началом работы {#before-you-begin}

1. [Установите исполняемый файл agentgateway]({{< link-hextra path="/documentation/setup/install/binary/" >}}).
2. Получите ключ API своего провайдера LLM (например, [OpenAI](https://platform.openai.com/api-keys)).
3. Клонируйте или запустите [Chatbot UI](https://github.com/mckaywrigley/chatbot-ui). Учтите, что последние версии Chatbot UI требуют бэкенд Supabase; полная настройка описана в README исходного проекта.

## Шаги {#steps}

{{% steps %}}

### Шаг 1: Настройте agentgateway {#step-1-configure-agentgateway}

Agentgateway можно настроить в веб-интерфейсе или в файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы создать такую же конфигурацию в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия.

1. Задайте ключ API OpenAI, создайте файл конфигурации с пустым разделом `llm` и запустите agentgateway. При сохранении модели веб-интерфейс проверяет наличие переменной среды `OPENAI_API_KEY`.

   ```sh
   export OPENAI_API_KEY='<your-api-key>'
   cat > config.yaml <<'EOF'
   llm:
     models: []
   EOF
   agentgateway -f config.yaml
   ```

2. Добавьте модель.
   1. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
   2. В раскрывающемся списке **Provider** выберите **OpenAI**.
   3. В поле **Incoming model match** замените стандартное `openai/*` на `*`.
   4. В **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`.

      {{< reuse-image src="img/ui-llm-model-passthrough.png" srcDark="img/ui-llm-model-passthrough-dark.png" alt="Панель Add model с провайдером OpenAI, сопоставлением *, переменной среды OPENAI_API_KEY и Incoming model в качестве исходящей модели" >}}

   5. Нажмите **Save model**.
3. Настройте обслуживание трафика LLM на порту `3001`.
   1. Откройте страницу **Gateway Overview**, например [http://localhost:15000/ui/](http://localhost:15000/ui/).
   2. В строке **LLM** нажмите **Settings**.
   3. Введите `3001` в **Port** и нажмите **Save settings**.

Веб-интерфейс записывает то же устаревшее поле `llm.port`, что и вкладка **Файл конфигурации**, а также пустой список `llm.gateways`. Если в конфигурации определены `gateways`, панель **Settings** показывает список **Gateway** вместо **Port** и привязывает трафик LLM к выбранному шлюзу. Кроме того, веб-интерфейс записывает провайдера как `openai`, а не `openAI`. Agentgateway принимает оба значения.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).

Agentgateway уже работает с новой конфигурацией, поэтому пропустите шаг 2.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Создайте `config.yaml`. Agentgateway слушает порт `3001`, чтобы не конфликтовать со стандартным портом Chatbot UI `3000`:

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  port: 3001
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

### Шаг 3: Направьте Chatbot UI на agentgateway {#step-3-point-chatbot-ui-at-agentgateway}

Задайте переменные среды Chatbot UI в его `.env.local`, чтобы запросы направлялись на шлюз вместо прямого обращения к OpenAI.

```sh
OPENAI_API_HOST=http://localhost:3001
OPENAI_API_KEY=placeholder
```

В следующей таблице описаны переменные среды:

| Переменная | Описание |
|---|---|
| `OPENAI_API_HOST` | Базовый URL прокси agentgateway. |
| `OPENAI_API_KEY` | Для запуска Chatbot UI требуется непустое значение, но оно не используется при вызове OpenAI — настоящий ключ хранит agentgateway. |

> [!NOTE]
> Если вы запускаете Chatbot UI через Docker, замените `localhost` на `host.docker.internal`, чтобы контейнер мог обращаться к agentgateway на хост-машине:
>
> ```sh
> docker run --rm -p 3000:3000 \
>   --add-host=host.docker.internal:host-gateway \
>   -e OPENAI_API_KEY=placeholder \
>   -e OPENAI_API_HOST=http://host.docker.internal:3001 \
>   ghcr.io/mckaywrigley/chatbot-ui:main
> ```
>
> Флаг `--add-host` обеспечивает правильное разрешение `host.docker.internal` в Linux.

Если вы используете сборку Chatbot UI с Supabase, эквивалентная настройка — поле базового URL OpenAI на пользовательском экране **Settings**; задайте `http://localhost:3001/v1`.

### Шаг 4: Отправьте сообщение {#step-4-send-a-message}

Откройте `http://localhost:3000` в браузере. Отправьте сообщение в чат. Проверьте в журналах agentgateway, что запрос был проксирован к провайдеру LLM. Должна появиться запись, похожая на следующую:

```
info  request gateway=default/default listener=llm route=internal/model:* endpoint=api.openai.com:443 http.method=POST http.path=/v1/chat/completions http.status=200 protocol=llm gen_ai.operation.name=chat gen_ai.provider.name=openai gen_ai.request.model=gpt-4o gen_ai.usage.input_tokens=4419 gen_ai.usage.output_tokens=10 duration=2195ms
```

{{% /steps %}}

## Следующие шаги {#next-steps}

{{< cards >}}
  {{< card path="/documentation/llm/cost-controls/virtual-keys/" title="Управление виртуальными ключами" subtitle="Применяйте ограничения частоты и бюджеты токенов к трафику LLM." >}}
  {{< card path="/documentation/llm/observability/" title="Наблюдаемость LLM" subtitle="Метрики, трассировки и журналы доступа для каждого вызова LLM." >}}
  {{< card path="/integrations/auth/" title="Добавление аутентификации" subtitle="Требуйте JWT от своего IdP до передачи вызовов LLM." >}}
{{< /cards >}}
