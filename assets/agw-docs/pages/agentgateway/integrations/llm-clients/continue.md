Настройте [Continue](https://continue.dev/), открытого ИИ-помощника программирования для VS Code, для маршрутизации запросов через agentgateway.

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Установите VS Code с [расширением Continue](https://marketplace.visualstudio.com/items?itemName=Continue.continue).

## Пример конфигурации agentgateway {#example-agentgateway-configuration}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Настройте agentgateway через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
{{< reuse "agw-docs/standalone/llm/clients/ui-openai-port-3000.md" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/continue-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/continue-config.md" >}}
{{% /version %}}

## Настройка Continue {#configure-continue}

1. Измените файл `~/.continue/config.yaml`, добавив конечную точку agentgateway. Если в файле уже есть список `models`, добавьте модель в него.
2. Сохраните файл и перезагрузите Continue в VS Code.

```yaml
name: agentgateway
version: 0.0.1
schema: v1
models:
  - name: agentgateway
    provider: openai
    model: gpt-4o-mini
    apiBase: http://localhost:3000/v1
```

{{% reuse "agw-docs/snippets/review-table.md" %}}

| Поле | Описание |
|-------|-------------|
| `name` | На верхнем уровне — имя конфигурации. В списке `models` — отображаемое имя в переключателе моделей Continue. |
| `version`, `schema` | Обязательные поля формата `config.yaml` Continue. Оставьте `schema: v1`. |
| `provider` | Укажите `openai` для любой конечной точки, совместимой с OpenAI. |
| `model` | Имя модели из конфигурации бэкенда agentgateway. |
| `apiBase` | URL agentgateway с путём `/v1`. |

## Проверка соединения {#verify-the-connection}

1. Откройте боковую панель Continue в VS Code (`Cmd + L` в macOS, `Ctrl + L` в Windows/Linux).
2. Выберите **agentgateway** в списке моделей.
3. Отправьте тестовое сообщение: «Здравствуйте, вы работаете?»
