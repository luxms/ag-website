Agentgateway предоставляет три способа фильтрации трафика Model Context Protocol (MCP) через виртуальный MCP-сервер. Используйте их отдельно или совместно:

* **Фильтруйте запрос** с помощью [процессоров защитных правил]({{< link-hextra path="/documentation/mcp/guardrails/processors" >}}) (`mcpGuardrails`). Проверяйте аргументы и результаты инструментов, отклоняя запрещённые вызовы или маскируя конфиденциальные данные. Удалённый процессор позволяет вызвать внешний сервис политик.
* **Фильтруйте цель** с помощью {{< conditional-text include-if="kubernetes" >}}[условия цели `condition`]({{< link-hextra path="/documentation/mcp/virtual/#target-conditions" >}}){{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}[условия цели `condition`]({{< link-hextra path="/integrations/mcp/servers/virtual/#target-conditions" >}}){{< /conditional-text >}}. Исключайте вышестоящий MCP-сервер до обращения к нему agentgateway.
* **Фильтруйте инструменты и другие ресурсы** с помощью {{< conditional-text include-if="kubernetes" >}}[авторизации MCP]({{< link-hextra path="/documentation/mcp/tool-access" >}}){{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[авторизации MCP (`mcpAuthorization`)]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[авторизации MCP (`mcpAuthorization`)]({{< link-hextra path="/documentation/configuration/security/mcp-authz" >}}){{< /version >}}{{< /conditional-text >}}. Скрывайте отдельные инструменты, промпты и ресурсы из списков и отклоняйте обращения к ним. Правила проверяют каждый элемент отдельно, позволяя разрешать одни инструменты и скрывать остальные.

Все три способа поддерживают выражения Common Expression Language (CEL), читающие атрибуты запроса, например заголовки и утверждения JWT. Отличаются область применения и время выполнения.

## Сравнение вариантов {#compare}

Сравните в таблице, что фильтрует каждый вариант, когда он выполняется и обращается ли agentgateway к вышестоящим серверам.

| | Фильтрация запроса | Фильтрация цели | Фильтрация инструментов и ресурсов |
|--|--|--|--|
| **Настройка** | {{% conditional-text include-if="kubernetes" %}}`backend.mcp.guardrails` в {{< reuse "agw-docs/snippets/policy.md" >}}{{% /conditional-text %}}{{% conditional-text include-if="standalone" %}}политика `mcpGuardrails`{{% /conditional-text %}} | {{% conditional-text include-if="kubernetes" %}}`spec.mcp.targets[].condition` в {{< reuse "agw-docs/snippets/backend.md" >}}{{% /conditional-text %}}{{% conditional-text include-if="standalone" %}}`condition` у цели MCP{{% /conditional-text %}} | {{% conditional-text include-if="kubernetes" %}}`backend.mcp.authorization` в {{< reuse "agw-docs/snippets/policy.md" >}}{{% /conditional-text %}}{{% conditional-text include-if="standalone" %}}политика `mcpAuthorization`{{% /conditional-text %}} |
| **Что фильтрует** | Один запрос или ответ MCP выбранных методов | Один вышестоящий MCP-сервер | Один инструмент, промпт или ресурс за раз |
| **Когда выполняется** | До передачи запроса, после получения ответа или на обоих этапах | При инициализации сеанса с состоянием или для каждого запроса без состояния | Для каждого элемента списка или обращения к отдельному элементу |
| **Доступные данные** | Полные параметры запроса (`mcp.params`) или результат ответа (`mcp.result`) и контекст запроса | Контекст запроса и имя цели (`mcp.target.name`) | Элемент, например `mcp.tool.name` и `mcp.tool.target`, и контекст запроса. Аргументы инструментов недоступны. |
| **Изменение содержимого** | Да. Маскирование или замена полей через CEL `transform` либо удалённый сервер ExtMCP. | Нет | Нет |
| **Обращение к вышестоящему серверу** | Нет, если запрос отклонён | Нет, если цель исключена | Да. Agentgateway инициализирует каждую включённую цель и запрашивает списки, затем удаляет запрещённые элементы. |
| **Что видит клиент** | Ошибку с вашим сообщением об отклонении. Для `tools/call` — результат инструмента с `isError: true`. | Виртуальный MCP-сервер без инструментов, промптов и ресурсов этой цели | Списки без запрещённых элементов. Запрещённые инструменты выглядят несуществующими. |

## Пример: запрет обращения клиента к MCP-серверу {#example}

Следующее правило авторизации скрывает инструменты цели `admin-tools` от клиентов без роли `admin`. Agentgateway по-прежнему инициализирует цель и отправляет ей запросы `tools/list` для этих клиентов.

{{< conditional-text include-if="kubernetes" >}}
```yaml
backend:
  mcp:
    authorization:
      action: Allow
      policy:
        matchExpressions:
          - 'mcp.tool.target != "admin-tools" || (has(jwt.roles) && "admin" in jwt.roles)'
```
{{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}
```yaml
mcpAuthorization:
  rules:
  - 'mcp.tool.target != "admin-tools" || (has(jwt.roles) && "admin" in jwt.roles)'
```
{{< /conditional-text >}}
Чтобы исключить `admin-tools` до обращения к ней agentgateway, перенесите проверку роли в `condition` цели:

{{< conditional-text include-if="kubernetes" >}}
```yaml
spec:
  mcp:
    targets:
    - name: public-tools
      static:
        host: public-tools.default.svc.cluster.local
        port: 80
    - name: admin-tools
      static:
        host: admin-tools.default.svc.cluster.local
        port: 80
      condition: 'has(jwt.roles) && "admin" in jwt.roles'
```
{{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}
```yaml
targets:
- name: public-tools
  mcp:
    host: http://public-tools:8080/mcp
- name: admin-tools
  mcp:
    host: http://admin-tools:8080/mcp
  condition: 'has(jwt.roles) && "admin" in jwt.roles'
```
{{< /conditional-text >}}
Оба примера требуют аутентифицированного запроса с утверждениями в переменной `jwt`. Не принимайте решения о доступе по заголовку, которым управляет клиент.

## Совместная работа вариантов {#order}

При запросе клиента к виртуальному MCP-серверу agentgateway применяет варианты в следующем порядке.

1. **Аутентификация**: если настроена аутентификация MCP или JWT, agentgateway сначала проверяет токен клиента. Полученные утверждения доступны всем трём вариантам как `jwt`.
2. **Условия целей**: agentgateway включает только цели, для которых условие возвращает `true`. При ошибке вычисления цель исключается. Условия проверяются при каждом запросе. В сеансе с сохранением состояния, который используется по умолчанию, каждый запрос должен выбирать те же цели, что и при инициализации. Иначе agentgateway возвращает `404` с сообщением `session not found`.
3. **Процессоры защитных правил запроса**: agentgateway по порядку запускает процессоры метода запроса. Первый отказ останавливает цепочку, и agentgateway не обращается ни к одной цели. Для методов с разветвлением, например `tools/list`, процессоры запускаются один раз для всего запроса.
4. **Авторизация вызовов**: при обращении к одному инструменту, промпту или ресурсу, например `tools/call`, авторизация MCP проверяет элемент. Если он запрещён, agentgateway отклоняет вызов.
5. **Запрос к серверу**: agentgateway передаёт запрос выбранной цели или всем выбранным целям.
6. **Авторизация списков**: для методов вроде `tools/list` авторизация MCP удаляет запрещённые элементы из ответа каждой цели. Затем agentgateway объединяет ответы и добавляет префиксы имён целей.
7. **Процессоры защитных правил ответа**: agentgateway запускает процессоры для ответа. Для метода с разветвлением они запускаются один раз для объединённого ответа.

## Дальнейшие действия {#next-steps}

* Отклоняйте запросы и ответы или маскируйте данные с помощью [защитных правил CEL]({{< link-hextra path="/documentation/mcp/guardrails/cel" >}}) или [удалённых защитных правил]({{< link-hextra path="/documentation/mcp/guardrails/setup" >}}).
* Условно включайте цели в {{< conditional-text include-if="kubernetes" >}}[виртуальном MCP-сервере]({{< link-hextra path="/documentation/mcp/virtual/#target-conditions" >}}){{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}[виртуальном MCP-сервере]({{< link-hextra path="/integrations/mcp/servers/virtual/#target-conditions" >}}){{< /conditional-text >}}.
* Скрывайте инструменты от клиентов с помощью {{< conditional-text include-if="kubernetes" >}}[авторизации MCP]({{< link-hextra path="/documentation/mcp/tool-access" >}}){{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[авторизации MCP]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[авторизации MCP]({{< link-hextra path="/documentation/configuration/security/mcp-authz" >}}){{< /version >}}{{< /conditional-text >}}.
