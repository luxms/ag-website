#### Запись исходящих вызовов в журнал доступа {#log-outbound-calls-from-access-logs}

В выражениях журнала доступа переменная `upstreamCalls` позволяет проверить исходящие HTTP-вызовы, выполненные для запроса, например вызовы целей MCP и внешних сервисов из политик. Список `upstreamCalls` заполняется, только если к нему обращается выражение журнала, трассировки или метрик. Вызовы целей MCP с транспортом `stdio` в список не входят, поскольку этот транспорт не использует HTTP.

Следующий пример добавляет в журнал доступа два поля:

- `mcp_token_audiences` — значение `aud` из токена Bearer, который получает каждая цель MCP в заголовке `authorization` после аутентификации бэкенда или обмена токена.
- `upstream_call_statuses` — тип, подтип, цель и код состояния HTTP каждого исходящего вызова.

{{< conditional-text include-if="kubernetes" >}}
```yaml
spec:
  frontend:
    accessLog:
      attributes:
        add:
        - name: mcp_token_audiences
          expression: 'upstreamCalls.filter(c, c.subtype == "Mcp" && has(c.request.headers.authorization) && c.request.headers.authorization.startsWith("Bearer ")).map(c, unvalidatedJwtPayload(c.request.headers.authorization.split(" ")[1]).aud)'
        - name: upstream_call_statuses
          expression: 'upstreamCalls.map(c, {"kind": c.kind, "subtype": c.subtype, "target": c.target, "status": c.response.code})'
```
{{< /conditional-text >}}
{{< conditional-text include-if="standalone" >}}
```yaml
frontendPolicies:
  accessLog:
    add:
      mcp_token_audiences: 'upstreamCalls.filter(c, c.subtype == "Mcp" && has(c.request.headers.authorization) && c.request.headers.authorization.startsWith("Bearer ")).map(c, unvalidatedJwtPayload(c.request.headers.authorization.split(" ")[1]).aud)'
      upstream_call_statuses: 'upstreamCalls.map(c, {"kind": c.kind, "subtype": c.subtype, "target": c.target, "status": c.response.code})'
```
{{< /conditional-text >}}

Ниже перечислены поля элементов `upstreamCalls`, используемые в примере. Полный список полей см. в {{< conditional-text include-if="kubernetes" >}}[справочнике CEL]({{< link-hextra path="/reference/cel/cel-context-interactive" >}}){{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}[справочнике CEL]({{< link-hextra path="/reference/cel/cel-context" >}}){{< /conditional-text >}}.

| Поле | Описание |
|-------|-------------|
| `kind` | `Primary` для запроса к бэкенду или `Policy` для внешнего вызова из политики. |
| `subtype` | Тип вызова, например `Mcp`, `Llm`, `ExtAuthz` или `Http`. |
| `target` | Для вызова MCP — имя цели MCP. Для остальных вызовов — адрес подключения в формате `host:port`. |
| `request.headers` | Заголовки, переданные бэкенду после его аутентификации. В переменной верхнего уровня `request.headers` сохраняются заголовки исходного запроса клиента. |
| `response.code` | Код состояния HTTP. Если ответ не получен, поле пустое. Причину ошибки можно узнать из поля `error`. |
