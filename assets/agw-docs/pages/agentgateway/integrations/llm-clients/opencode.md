Направляйте запросы LLM из [OpenCode](https://opencode.ai/) через agentgateway. В этом руководстве OpenCode использует виртуальный ключ, а ключ API провайдера остаётся на хосте шлюза.

О подключении OpenCode к серверам MCP через agentgateway см. [Клиент MCP OpenCode]({{< link-hextra path="/integrations/mcp/clients/opencode/" >}}).

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Получите [ключ API OpenAI](https://platform.openai.com/api-keys) и сохраните его в переменной окружения `OPENAI_API_KEY`. Конфигурация этого руководства читает ключ из неё.

   ```sh
   export OPENAI_API_KEY=<your-api-key>
   ```

3. [Установите OpenCode](https://opencode.ai/docs/). Это руководство проверено с OpenCode 1.18.35.

{{< reuse "agw-docs/snippets/llm-client-setup-callout.md" >}}

## Настройка agentgateway {#configure-agentgateway}

Настройте модель OpenAI и виртуальный ключ для OpenCode. При пересылке запросов agentgateway заменяет виртуальный ключ ключом API OpenAI.

1. Создайте файл конфигурации. Перечислите все модели, доступные OpenCode. Запросы других моделей отклоняются. Чтобы предоставить все модели провайдера одной записью, см. [Выбор способа предоставления моделей]({{< link-hextra path="/documentation/llm/about/#choose-how-to-expose-models" >}}).

   ```yaml
   cat > config.yaml << 'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     policies:
       apiKey:
         mode: strict
         keys:
         - key: vk-opencode-4f9c2a
           metadata:
             user: alice
     models:
     - name: gpt-4o-mini
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   EOF
   ```

   | Параметр | Описание |
   | -- | -- |
   | `apiKey.keys` | Виртуальный ключ для OpenCode. Используйте отдельный ключ для каждого пользователя или рабочего пространства, чтобы независимо отзывать доступ. См. [Виртуальные ключи]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}). |
   | `params.apiKey` | Ключ OpenAI. О ротации через файл без перезапуска см. [Ключи API провайдеров]({{< link-hextra path="/documentation/llm/api-keys/" >}}). |

2. Запустите agentgateway.

   ```sh
   agentgateway -f config.yaml
   ```

## Подключение OpenCode к agentgateway {#connect-opencode-to-agentgateway}

1. Сохраните виртуальный ключ в переменной окружения.

   ```sh
   export AGENTGATEWAY_API_KEY='vk-opencode-4f9c2a'
   ```

2. Создайте `opencode.json` в каталоге проекта. Для общих настроек всех проектов используйте `~/.config/opencode/opencode.json`.

   ```sh
   cat > opencode.json <<'EOF'
   {
     "$schema": "https://opencode.ai/config.json",
     "model": "agentgateway/gpt-4o-mini",
     "provider": {
       "agentgateway": {
         "npm": "@ai-sdk/openai-compatible",
         "name": "Agentgateway",
         "options": {
           "baseURL": "http://localhost:4000/v1",
           "apiKey": "{env:AGENTGATEWAY_API_KEY}"
         },
         "models": {
           "gpt-4o-mini": {
             "name": "gpt-4o-mini"
           }
         }
       }
     }
   }
   EOF
   ```

   | Параметр | Описание |
   | -- | -- |
   | `model` | Модель по умолчанию в формате `<provider>/<model>`. |
   | `provider.agentgateway.npm` | Пакет AI SDK для API, совместимого с OpenAI. |
   | `options.baseURL` | Адрес agentgateway. Суффикс `/v1` обязателен. |
   | `options.apiKey` | Читает виртуальный ключ из `AGENTGATEWAY_API_KEY`, чтобы не хранить его в файле. Также можно ввести ключ командой `/connect` OpenCode. |
   | `models` | Модели, обслуживаемые agentgateway. Используйте те же имена, что и в `models` конфигурации agentgateway. |

3. Запустите OpenCode из того же каталога.

   ```sh
   opencode
   ```

## Проверка соединения {#verify-the-connection}

1. Отправьте промпт в OpenCode или выполните один промпт из командной строки:

   ```sh
   opencode run "Say hello"
   ```

2. Убедитесь, что запрос появился в журналах agentgateway.

   Пример вывода:

   ```
   info  request gateway=default/default listener=llm route=internal/llm:request endpoint=api.openai.com:443 http.method=POST http.path=/v1/chat/completions http.status=200 protocol=llm gen_ai.operation.name=chat gen_ai.provider.name=openai gen_ai.request.model=gpt-4o-mini ...
   ```

Если виртуальный ключ отсутствует, неизвестен или отозван, OpenCode показывает ответ `401` от agentgateway.

{{< version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
```
Error: Unauthorized: api key authentication failure: invalid credentials
```
{{< /version >}}
{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
```
Error: Unauthorized: authentication failed
```

Журналы agentgateway фиксируют причину, например `api key authentication failure: invalid credentials`.
{{< /version >}}

## Дальнейшие действия {#next-steps}

{{< cards >}}
  {{< card path="/documentation/llm/cost-controls/virtual-keys/" title="Виртуальные ключи" subtitle="Защита ключей провайдеров с необязательными бюджетами и учётом использования" >}}
{{< /cards >}}
