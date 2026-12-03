Настройте исполняемый файл agentgateway для маршрутизации запросов генерации ответов в чате к провайдеру LLM.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/quickstart/install-prereq.md" >}}

2. Получите учётные данные нужного провайдера. Ниже описаны ключи API, облачные учётные данные, GitHub Copilot, собственные провайдеры и локальные модели Ollama.

## Порядок действий {#steps}

Направляйте запросы провайдеру LLM через agentgateway.

{{< version include-if="1.2.x,1.1.x,1.0.x" >}}
{{% steps %}}

### Шаг 1: Задайте ключ API {#step-1-set-your-api-key}

Сохраните ключ API OpenAI в переменной окружения, чтобы agentgateway мог проходить аутентификацию в API.

```sh
export OPENAI_API_KEY='<your-api-key>'
```

### Шаг 2: Создайте конфигурацию {#step-2-create-the-configuration}

Создайте `config.yaml` с моделью LLM для OpenAI. Эта конфигурация использует упрощённый формат LLM для маршрутизации трафика к бэкенду OpenAI.

```yaml
cat > config.yaml << 'EOF'
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: {{< reuse "agw-docs/snippets/openai-model.md" >}}
    provider: openAI
    params:
      model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
      apiKey: "$OPENAI_API_KEY"
EOF
```

### Шаг 3: Запустите agentgateway {#step-3-start-agentgateway}

Запустите agentgateway с файлом конфигурации.

```sh
agentgateway -f config.yaml
```

Пример вывода:

```
info  state_manager  loaded config from File("config.yaml")
info  app            serving UI at http://localhost:15000/ui
info  proxy::gateway started bind  bind="bind/4000"
```

### Шаг 4: Отправьте запрос генерации ответа в чате {#step-4-send-a-chat-completion-request}

Из другого терминала отправьте запрос к конечной точке генерации ответов в чате.

```sh
curl -s http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "{{< reuse "agw-docs/snippets/openai-model.md" >}}",
    "messages": [{"role": "user", "content": "Say hello in one sentence."}]
  }' | jq .
```

Пример вывода (сокращённый):

```json
{
  "choices": [
    {
      "message": {
        "role": "assistant",
        "content": "Hello! How can I help you today?"
      }
    }
  ]
}
```

{{% /steps %}}
{{< /version >}}

<!-- Keep whole tab groups together: Hextra tabs must be direct children of
     their tabs shortcode, so a version gate cannot wrap an individual tab. -->
{{< version include-if="1.3.x,1.4.x,1.5.x,2.2.x" >}}
{{< reuse "agw-docs/standalone/quickstart/1.5-earlier/llm-ui-providers.md" >}}
{{< /version >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}
{{< reuse "agw-docs/standalone/quickstart/llm-ui-providers.md" >}}
{{< /version >}}

## Дальнейшие действия {#next-steps}

Изучите другие руководства по работе с LLM через agentgateway.

{{< cards >}}
  {{< card path="/documentation/llm/cost-controls/virtual-keys/" title="Управление виртуальными ключами" subtitle="Управляйте ключами API и расходами с помощью ограничений частоты запросов к LLM." >}}
  {{< card path="/documentation/llm/observability/" title="Наблюдаемость LLM" subtitle="Просматривайте метрики, трассировки и журналы трафика LLM." >}}
  {{< card path="/integrations/llm/providers/" title="Справочник провайдеров" subtitle="Настройте аутентификацию и параметры поддерживаемых провайдеров LLM." >}}
{{< /cards >}}
