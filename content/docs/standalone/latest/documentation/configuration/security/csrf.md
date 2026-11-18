---
title: CSRF
weight: 11
description: "Защититесь от подделки межсайтовых запросов с помощью проверки источника."
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

## О защите от CSRF {#about-csrf-protection}

Согласно [OWASP](https://community.owasp.org/attacks/csrf), CSRF определяется так:

> Подделка межсайтовых запросов (CSRF) — атака, заставляющая пользователя выполнять нежелательные действия в веб-приложении, где он уже аутентифицирован. С помощью социальной инженерии, например ссылки в письме или чате, злоумышленник может обманом побудить пользователя выполнить выбранные им действия. Для обычного пользователя успешная атака CSRF может привести к изменяющим состояние запросам: переводу средств, смене адреса электронной почты и другим. Если жертва использует административную учётную запись, CSRF может скомпрометировать всё веб-приложение.

Для предотвращения атак CSRF политика выполняет многоуровневую проверку и разрешает или блокирует запросы по их свойствам. Она проверяет совпадение источника запроса с адресом назначения. При несовпадении возвращается ошибка 403 Forbidden. В отличие от CORS, защита CSRF работает со всеми HTTP-клиентами, а не только с браузерами.

Для запросов без `Sec-Fetch-Site` политика сравнивает хост и порт в заголовке `Origin` с заголовком `Host`. Схема игнорируется: источник `https://www.example.com` соответствует обычному HTTP-запросу к `www.example.com`. Заголовок `Origin: null` считается межсайтовым запросом и отклоняется, если `additionalOrigins` не содержит `null`.

Следующая диаграмма показывает пример обработки запроса CSRF:
```mermaid
sequenceDiagram
    participant Attacker as Malicious Site<br/>(attacker.com)
    participant User as User's Browser
    participant AGW as AgentGateway Proxy
    participant Backend as Backend Service

    Note over Attacker,Backend: CSRF Attack Attempt

    Attacker->>User: Trick user into visiting<br/>malicious page with hidden form
    User->>AGW: POST /api/action<br/>Origin: malicioussite.com<br/>Cookie: session=abc123

    AGW->>AGW: CSRF validation:<br/>Origin (malicioussite.com)<br/>vs Destination (api.example.com)

    alt Origin does NOT match destination<br/>and NOT in additionalOrigins
        AGW-->>User: 403 Forbidden<br/>"CSRF validation failed"
        Note over User,AGW: Attack blocked
    end

    Note over User,Backend: Legitimate Request

    User->>AGW: POST /api/action<br/>Origin: allowThisOne.example.com<br/>Cookie: session=abc123

    AGW->>AGW: CSRF validation:<br/>Origin in additionalOrigins list
    AGW->>Backend: Forward request
    Backend-->>AGW: 200 OK
    AGW-->>User: 200 OK
```

### Разрешённые запросы {#allowed-requests}

Разрешаются следующие запросы.

- Безопасные методы (`GET`, `HEAD`, `OPTIONS`) из любого источника.
- Запросы из того же источника: хост и порт в `Origin` совпадают с `Host` независимо от схемы.
- Запросы из источников, указанных в `additionalOrigins`.
- Запросы с `Sec-Fetch-Site: same-origin` или `Sec-Fetch-Site: none`.

### Заблокированные запросы {#blocked-requests}

Следующие запросы блокируются ответом `403 Forbidden` с сообщением "CSRF validation failed".

- Межсайтовые запросы с `Sec-Fetch-Site: cross-site`, кроме доверенных.
- Межсайтовые запросы, где `Origin` не совпадает с `Host`, кроме доверенных.
- Запросы без `Sec-Fetch-Site` с `Origin: null`, кроме доверенных.
- Некорректные заголовки `Origin` в межсайтовом контексте.

> [!NOTE]
> Атаки CSRF направлены на запросы, изменяющие состояние, поэтому фильтр действует только на HTTP-запросы с такими методами, как `POST` и `PUT`.

## Конфигурация {#configuration}

{{< reuse "agw-docs/snippets/review-configuration.md" >}}

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    csrf:
      additionalOrigins:
      - "https://www.example.com"
      - "https://trusted.domain.com"
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- policies:
    csrf:
      additionalOrigins:
      - "https://www.example.com"
      - "https://trusted.domain.com"
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}

Параметр `additionalOrigins` содержит список доверенных источников, которым разрешены межсайтовые запросы.
- Формат: `"scheme://host[:port]"`. Для разрешения запросов с заголовком `Origin: null` добавьте `"null"`.
- Примеры: `"https://www.example.com"`, `"http://localhost:3000"`

Для строгой защиты CSRF, запрещающей все межсайтовые запросы, задайте пустой список `additionalOrigins`, как в следующей политике маршрута.

```yaml
policies:
  csrf:
    additionalOrigins: []
```
