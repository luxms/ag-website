Настройте [Cursor](https://cursor.com/), редактор кода с ИИ, для маршрутизации запросов к LLM через прокси agentgateway.

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. [Установите Cursor](https://cursor.com/).

{{< reuse "agw-docs/snippets/llm-client-setup-callout.md" >}}

## Пример конфигурации agentgateway {#example-agentgateway-configuration}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Настройте agentgateway через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
{{< reuse "agw-docs/standalone/llm/clients/ui-openai-port-3000.md" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/cursor-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/cursor-config.md" >}}
{{% /version %}}

## Настройка Cursor {#configure-cursor}

1. Откройте настройки Cursor.
   - **macOS**: `Cmd + ,` or **Cursor** > **Settings**
   - **Windows/Linux**: `Ctrl + ,` or **File** > **Preferences** > **Settings**

2. Перейдите на вкладку **Models**.

3. Включите **Override OpenAI Base URL** и введите адрес agentgateway с путём `/v1`. Cursor добавляет к нему `/chat/completions`. Без `/v1` agentgateway не распознаёт запрос генерации ответа в чате и передаёт его провайдеру без изменений.

   ```
   http://localhost:3000/v1
   ```

   > [!NOTE]
   > Передавать учётные данные провайдера LLM, например ключ API, через Cursor не требуется. Они настроены в agentgateway. Отключите в Cursor все переопределения ключей API.

## Проверка соединения {#verify-the-connection}

1. Откройте панель чата Cursor (`Cmd + L` в macOS, `Ctrl + L` в Windows/Linux).
2. Отправьте сообщение, например «проверка».
3. Cursor получит ответ через бэкенд agentgateway.
