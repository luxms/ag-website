Настройте [GitHub Copilot](https://github.com/features/copilot) в VS Code для маршрутизации запросов через agentgateway.

> [!NOTE]
> Для настройки собственной конечной точки GitHub Copilot требуется план GitHub Copilot Business или Enterprise. Индивидуальные планы Copilot не поддерживают собственные конечные точки прокси. Подробнее см. [документацию GitHub Copilot](https://docs.github.com/en/copilot/reference/copilot-allowlist-reference).

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Установите VS Code с [расширением GitHub Copilot](https://marketplace.visualstudio.com/items?itemName=GitHub.copilot).
3. Убедитесь, что у вас есть подписка GitHub Copilot Business или Enterprise.

{{< reuse "agw-docs/snippets/llm-client-setup-callout.md" >}}

## Пример конфигурации agentgateway {#example-agentgateway-configuration}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Настройте agentgateway через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
{{< reuse "agw-docs/standalone/llm/clients/ui-openai-port-3000.md" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/github-copilot-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/github-copilot-config.md" >}}
{{% /version %}}

## Настройка GitHub Copilot {#configure-github-copilot}

1. Откройте настройки VS Code (`Cmd + ,` в macOS, `Ctrl + ,` в Windows/Linux).

2. Найдите `github.copilot` в строке поиска настроек.

3. Укажите адрес agentgateway в качестве URL прокси. Нажмите **Edit in settings.json** и добавьте:

   ```json
   {
     "github.copilot.advanced": {
       "debug.overrideProxyUrl": "http://localhost:3000/v1"
     }
   }
   ```

4. Сохраните файл и перезагрузите VS Code (`Cmd + Shift + P` > **Developer: Reload Window**).

## Проверка соединения {#verify-the-connection}

1. Откройте файл с кодом в VS Code.
2. Начните вводить код и дождитесь предложений Copilot.
3. Откройте панель чата Copilot (`Cmd + Shift + I` в macOS, `Ctrl + Shift + I` в Windows/Linux) и отправьте тестовое сообщение.
