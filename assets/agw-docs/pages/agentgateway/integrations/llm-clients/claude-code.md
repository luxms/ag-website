Настройте [Claude Code](https://code.claude.com/docs), CLI программирования с ИИ от Anthropic, для маршрутизации запросов LLM через прокси agentgateway.

Основной сценарий — направлять Claude Code к бэкендам LLM сторонних провайдеров, например vLLM, Ollama или любому провайдеру, совместимому с OpenAI, для оптимизации расходов и гибкости. Также можно настроить прямую маршрутизацию в Anthropic или использовать учётную запись Claude Teams.

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Установите [Claude Code CLI](https://code.claude.com/docs) (`npm install -g @anthropic-ai/claude-code`).

{{< reuse "agw-docs/snippets/llm-client-setup-callout.md" >}}

> [!NOTE]
> Переменная окружения `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` отключает экспериментальные бета-возможности Claude Code. Обычно она **не нужна** при проксировании к сторонним бэкендам или обычной маршрутизации в Anthropic.
>
> Задавайте эту переменную только при ошибках вроде `Extra inputs are not permitted` при использовании расширенных возможностей Anthropic, например экспериментального перевода или расширенных рассуждений. Для стороннего бэкенда переменную можно не задавать.

## Настройка agentgateway с бэкендом, совместимым с OpenAI {#configure-agentgateway-with-openai-compatible-backend}

Направьте Claude Code к любому провайдеру LLM, совместимому с OpenAI, например vLLM, Ollama или локальным языковым моделям. Это рекомендуемый подход для экономичного и гибкого развёртывания.

### Настройка agentgateway {#openai-setup}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Настройте agentgateway через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы создать такую же конфигурацию в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия.

1. Создайте файл конфигурации с пустым разделом `llm` и запустите agentgateway.

   ```sh
   cat > config.yaml <<'EOF'
   llm:
     models: []
   EOF
   agentgateway -f config.yaml
   ```

2. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
3. В списке **Provider** выберите **OpenAI**.
4. В поле **Incoming model match** замените значение по умолчанию `openai/*` на `*`.
5. В поле **Provider API key** выберите **API key** и введите `mock-key`.
6. В поле **Outgoing model** выберите **Explicit**. В поле **Explicit outgoing model** введите `Qwen/Qwen3-32B`. Замените её моделью, которую обслуживает ваш бэкенд.
7. В форме нет поля `params.baseUrl`. Нажмите значок **Raw** (`<>`) в заголовке панели и добавьте `baseUrl: "http://localhost:8000/v1"` в `params`. Замените URL конечной точкой вашего провайдера, совместимого с OpenAI.
8. Нажмите **Save model**.

Веб-интерфейс записывает провайдера как `openai`, а не `openAI`. Agentgateway принимает оба значения. Если удобнее задать базовый URL через поле формы, выберите провайдера **Custom**. У него есть поле **Base URL**, и он записывает блок провайдера `custom` вместо `openAI`.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/claude-code-openai-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/claude-code-openai-config.md" >}}
{{% /version %}}

### Подключение Claude Code {#openai-connect}

1. Настройте Claude Code на ваш экземпляр agentgateway.

   ```bash
   export ANTHROPIC_BASE_URL="http://localhost:4000"
   ```

2. Проверьте соединение.

   ```bash
   claude -p "Hello"
   ```

## Настройка agentgateway с бэкендом Anthropic {#configure-agentgateway-with-anthropic-backend}

Также можно направить Claude Code непосредственно в Anthropic API через agentgateway. Это удобно для прямого доступа к новым моделям или возможностям Anthropic.

### Получение ключа API Anthropic {#anthropic-api-key}

1. Получите ключ API Anthropic в [Anthropic Console](https://platform.claude.com).

2. Экспортируйте ключ API Anthropic.

   ```bash
   export ANTHROPIC_API_KEY="sk-ant-your-key-here"
   ```

### Настройка agentgateway {#anthropic-setup}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Настройте agentgateway через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы создать такую же конфигурацию в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия в терминале, где вы экспортировали ключ.

1. Создайте файл конфигурации с пустым разделом `llm` и запустите agentgateway. При сохранении модели веб-интерфейс проверяет наличие переменной окружения `ANTHROPIC_API_KEY`.

   ```sh
   cat > config.yaml <<'EOF'
   llm:
     models: []
   EOF
   agentgateway -f config.yaml
   ```

2. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
3. В списке **Provider** выберите **Anthropic**.
4. В поле **Incoming model match** замените значение по умолчанию `anthropic/*` на `*`.
5. В поле **Provider API key** выберите **Env var** и введите `ANTHROPIC_API_KEY`.

   {{< reuse-image src="img/ui-llm-add-model-anthropic-wildcard.png" srcDark="img/ui-llm-add-model-anthropic-wildcard-dark.png" alt="Панель добавления модели с выбранным Anthropic, шаблоном * для входящих запросов и ключом API из переменной окружения ANTHROPIC_API_KEY" >}}

6. Нажмите **Save model**.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/claude-code-anthropic-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/claude-code-anthropic-config.md" >}}
{{% /version %}}

### Подключение Claude Code {#anthropic-connect}

1. Настройте Claude Code.

   ```bash
   export ANTHROPIC_BASE_URL="http://localhost:4000"
   ```

2. Проверьте соединение.

   ```bash
   claude -p "Hello"
   ```

   Пример вывода:

   ```
   Hello! How can I help you today?
   ```

   Если появилась ошибка вроде `API Error: 400 context_management: Extra inputs are not permitted`, Claude Code отправляет экспериментальные бета-параметры, пока не поддерживаемые agentgateway. Отключите экспериментальные бета-возможности и повторите запрос.

   ```bash
   export CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1
   claude -p "Hello"
   ```

> [!NOTE]
> О закреплении модели, расширенных рассуждениях и других настройках см. [Провайдер Anthropic]({{< link-hextra path="/integrations/llm/providers/anthropic" >}}).

## Учётная запись Claude Teams или Pro {#claude-teams-or-pro-account}

С учётной записью Claude Teams или Pro можно использовать agentgateway для маршрутизации запросов без ключа API. Аутентификация выполняется через OAuth по вашей подписке Claude.

1. Создайте файл конфигурации. Agentgateway слушает порт `4001` и направляет запросы в Anthropic.

   ```bash
   cat > config.yaml << 'EOF'
   gateways:
     default:
       port: 4001
       protocol: HTTP
   llm:
     models:
     - name: '*'
       provider: anthropic
   EOF
   ```

2. Запустите agentgateway.

   ```bash
   agentgateway -f config.yaml
   ```

3. Задайте переменную окружения `ANTHROPIC_BASE_URL`, чтобы направить Claude Code к шлюзу.

   ```bash
   export ANTHROPIC_BASE_URL="http://localhost:4001/"
   ```

4. Проверьте соединение.

   ```bash
   claude -p "Hello"
   ```

## Дальнейшие действия {#next-steps}

{{< cards >}}
  {{< card path="/integrations/llm/providers/anthropic" title="Провайдер Anthropic" subtitle="Полная конфигурация провайдера Anthropic" >}}
  {{< card path="/documentation/llm/prompt-guards/" title="Защита промптов" subtitle="Настройка защитных проверок запросов и ответов LLM" >}}
{{< /cards >}}
