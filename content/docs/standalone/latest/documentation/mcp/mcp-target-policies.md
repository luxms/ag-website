---
title: Политики целей MCP
weight: 50
description: "Применяйте политики к отдельному MCP-серверу внутри мультиплексированного (виртуального) MCP-бэкенда."
---

Применяйте политики на уровне цели MCP, чтобы управлять отдельными MCP-серверами внутри мультиплексированного бэкенда.


## Обзор {#overview}

Политики целей MCP позволяют настраивать отдельные цели MCP-бэкенда вместо применения общих политик ко всем его целям. Это удобно при подключении нескольких MCP-серверов с разными требованиями к аутентификации или маршрутизации.

Политики объединяются от уровня группы бэкендов к уровню цели. Более конкретные политики имеют приоритет.

### Рекомендации {#best-practices}

- **Задавайте общие настройки на уровне бэкенда**: применяйте общие политики к бэкенду, чтобы уменьшить дублирование.
- **Используйте политики целей для исключений**: переопределяйте настройки целей, которым нужно другое поведение.
- **Явно настраивайте авторизацию**: всегда задавайте `mcpAuthorization` на маршруте, в `mcp.policies` или в политиках бэкенда, даже если политика разрешающая.
- **Проверяйте наследование политик**: убедитесь в корректности объединения политик по журналам и проверкам доступа.

### Поддерживаемые типы политик {#supported-policy-types}

На уровне цели MCP можно настроить следующие политики.

| Политика | Описание |
|--------|-------------|
| `backendAuth` | Аутентификация в бэкенде (API-ключ, сквозная передача, AWS, GCP, Azure) |
| `backendTLS` | Настройка TLS для подключений к бэкенду |
| `requestHeaderModifier` | Изменение заголовков запроса |
| `transformations` | Изменение данных запроса и ответа для этой цели |
| `http` | Настройки HTTP для соединения, например `requestTimeout` |
| `tcp` | Настройки TCP для соединения, например `connectTimeout` |
| `backendTunnel` | Подключение через прямой прокси |

Политики цели применяются к соединению, которое agentgateway открывает с ней. Цели `stdio` их не поддерживают, поскольку у дочернего процесса нет соединения с бэкендом. Цель `stdio` с полем `policies` не проходит проверку.

На уровне цели MCP **не поддерживаются** следующие политики.
- `mcpAuthorization` и `mcpGuardrails`: применяются ко всем целям. Настройте их на маршруте, в `mcp.policies` или в политиках бэкенда.
- `ai`: политики обработки LLM, например проверки промптов, переопределения, значения по умолчанию и псевдонимы моделей. Настройте их на бэкенде.
- `a2a`: отмечает трафик как межагентный. Настройте эту политику на бэкенде.
- `responseHeaderModifier`: меняет заголовки ответа. Настройте их изменение на маршруте или бэкенде.

### Наследование политик {#policy-inheritance}

Политики объединяются иерархически:

1. **Уровень группы бэкендов**: политики в `backends[].policies`
2. **Уровень цели**: политики в `backends[].mcp.targets[].policies`

Политики цели переопределяют политики бэкенда того же типа.

## Перед началом {#before-you-begin}

[Настройте мультиплексированные MCP-бэкенды]({{< link-hextra path="/integrations/mcp/servers/virtual" >}}).

## Примеры конфигурации {#configuration-examples}

Политики целей задаются в `mcp.targets[].policies`.

### Аутентификация для каждой цели {#authentication-per-target}

Используйте разные способы аутентификации для разных целей.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  targets:
  - name: service-a
    mcp:
      host: https://service-a.example.com/mcp
    policies:
      backendAuth:
        key: "$SERVICE_A_API_KEY"
      backendTLS:
        hostname: service-a.example.com
  
  - name: service-b
    mcp:
      host: https://service-b.example.com/mcp
    policies:
      backendAuth:
        key: "$SERVICE_B_API_KEY"
      backendTLS:
        hostname: service-b.example.com
```

### Настройки подключения для каждой цели {#connection-settings-per-target}

Настройте подключение к отдельной цели. В следующем примере только для `service-a` задан более длительный тайм-аут запроса и тайм-аут подключения.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  targets:
  - name: service-a
    mcp:
      host: https://service-a.example.com/mcp
    policies:
      http:
        requestTimeout: 30s
      tcp:
        connectTimeout: 5s
```

| Поле | Описание |
|-------|-------------|
| `policies.http.requestTimeout` | Предельное время ожидания ответа от цели. |
| `policies.tcp.connectTimeout` | Предельное время установки соединения TCP с целью. |

## Дополнительные сведения {#learn-more}

- [Авторизация MCP]({{< link-hextra path="/documentation/mcp/mcp-authz" >}})
- [Аутентификация в бэкендах]({{< link-hextra path="/documentation/configuration/security/backend-authn" >}})
- [Справочник конфигурации]({{< link-hextra path="/reference/configuration/schema/" >}})
