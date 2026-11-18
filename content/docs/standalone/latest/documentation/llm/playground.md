---
title: Площадка тестирования LLM
weight: 85
description: Отправьте тестовый запрос генерации ответа в чате через шлюз из веб-интерфейса agentgateway.
---

Используйте встроенную площадку тестирования LLM в веб-интерфейсе agentgateway, чтобы отправить запрос генерации ответа в чате настроенному провайдеру LLM. Площадка отправляет настоящий запрос через шлюз, позволяя проверить провайдера, модель и политики до подключения приложения к agentgateway.

> [!NOTE]
> Площадка тестирования LLM доступна в веб-интерфейсе agentgateway начиная с версии 1.3.

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Настройте хотя бы одного провайдера LLM. Примеры см. в разделах [OpenAI]({{< link-hextra path="/integrations/llm/providers/openai/" >}}) или любого [провайдера, совместимого с OpenAI]({{< link-hextra path="/integrations/llm/providers/custom/" >}}).

## Отправка тестового запроса {#send-a-test-request}

1. Запустите agentgateway с вашей конфигурацией LLM.

   ```sh
   agentgateway -f config.yaml
   ```

2. Откройте [площадку тестирования LLM](http://localhost:15000/ui/llm/playground/).

3. Если появится уведомление **Browser access is not allowed**, нажмите **Apply CORS**, чтобы площадка тестирования могла обращаться к слушателю LLM из веб-интерфейса.

4. В списке **Model** выберите модель. Если конфигурация использует шаблон `*`, введите конкретное имя в поле **Specific model**, например `gpt-4o-mini`.

5. Необязательно: раскройте **System prompt**, чтобы просмотреть или изменить системный промпт.

6. В поле **User message** введите промпт, например `Say hello to agentgateway`, и нажмите **Send**.

7. Убедитесь, что шлюз направляет запрос провайдеру и возвращает ответ в панели чата. Каждый ответ также показывает провайдера, модель, задержку и использование токенов.

   {{< reuse-image-light src="img/ui-llm-playground.png" >}}
   {{< reuse-image-dark srcDark="img/ui-llm-playground-dark.png" >}}

## Поведение аутентификации {#authentication-behavior}

При отправке запросов шлюзу площадки тестирования LLM и MCP не передают учётные данные браузера, включая cookies и базовую HTTP-аутентификацию.

Для bearer-токена на площадке LLM выберите сохранённый ключ в **Virtual API key**. Либо выберите **Raw value** и введите токен в **Raw API key**. Площадка отправляет его в заголовке `Authorization: Bearer`.

На площадке MCP раскройте **Authorization header** и введите токен в **Bearer token**.

## Дальнейшие действия {#next-steps}

- [Наблюдение за трафиком LLM]({{< link-hextra path="/documentation/llm/observability/" >}}) с помощью метрик, журналов и трассировок.
- Проверяйте выражения CEL на [площадке тестирования CEL]({{< link-hextra path="/reference/cel/playground/" >}}).
