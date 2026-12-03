---
title: VS Code
weight: 5
description: Подключите VS Code с GitHub Copilot к agentgateway.
---

Настройте Visual Studio Code для работы с **agentgateway** через встроенную поддержку MCP в GitHub Copilot.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/prereq-mcp-clients.md" >}}

* Установите **VS Code (1.92+)** с расширением **GitHub Copilot**.
* Включите **GitHub Copilot Chat**.
* В GitHub Copilot Chat убедитесь, что активен **Agent Mode** (инструменты MCP используются преимущественно в режиме «Agent» Copilot).

## Конфигурация сервера {#server-configuration}

Настройте сервер MCP в файле `mcp.json` в корне проекта. Другие расположения файлов описаны в документации [VS Code](https://code.visualstudio.com/docs/agent-customization/mcp-servers). Если сервер MCP работает на другом хосте или порту, измените URL соответствующим образом.

```json
{
  "servers": {
    "agentgateway": {
      "type": "http",
      "url": "http://localhost:3000/mcp"
    }
  }
}
```

> [!NOTE]
> Если узел MCP, например GitHub Copilot, отклоняет знак `+` в URI ресурсов `ui://`, а вы объединяете серверы MCP, возвращающие приложения MCP, задайте переменной окружения `AGENTGATEWAY_MCP_UI_URI_DELIMITER` значение `_`, `-`, `.` или `~`. См. [«Приложения MCP»]({{< link-hextra path="/documentation/mcp/apps" >}}).

## Аутентификация {#authentication}

В зависимости от конфигурации используйте встроенный процесс аутентификации MCP или передайте bearer-токен вручную.

### Вариант 1: встроенный процесс аутентификации MCP {#option-1-native-mcp-authentication-flow}

Если прокси agentgateway настроен на провайдера OIDC/OAuth, например Okta или Entra ID, VS Code автоматически обнаружит требование аутентификации и предложит **Sign In** во всплывающем окне браузера.

```json
{
  "servers": {
    "agentgateway": {
      "type": "http",
      "url": "http://localhost:3000/mcp"
    }
  }
}
```

### Вариант 2: bearer-токен вручную {#option-2-manual-bearer-token}

Чтобы передать токен явно, например при локальной разработке или простой настройке с ключом API, используйте объект `headers`.

```json
{
  "servers": {
    "agentgateway": {
      "type": "http",
      "url": "http://localhost:3000/mcp",
      "headers": {
        "Authorization": "Bearer your-token-here"
      }
    }
  }
}
```

## Проверка соединения {#verify-the-connection}

Запустите agentgateway с конфигурацией, содержащей URL, указанный в файле `mcp.json`.

В VS Code:

1. **Перезагрузите окно:** нажмите `Cmd/Ctrl + Shift + P`, найдите и выберите **"Developer: Reload Window"**.
2. **Откройте чат:** откройте панель GitHub Copilot Chat.
3. **Включите режим агента:** убедитесь, что в списке внизу чата выбран **Agent**.
4. **Проверьте инструменты:** нажмите значок **Tools** в меню поля чата. В списке инструментов найдите `agentgateway` и раскройте его, чтобы увидеть доступные инструменты сервера MCP.
5. **Проверьте вызов:** в поле чата введите `#` и имя инструмента, например `#get_k8s_logs`, чтобы выполнить его.
