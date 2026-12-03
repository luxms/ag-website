---
title: TLS для бэкендов
weight: 10
description: "Настройте TLS для защищённых подключений к сервисам бэкендов."
---

Применяется к: {{< badge content="Бэкенд" path="/documentation/configuration/backends/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

По умолчанию запросы к бэкендам используют HTTP.
Для HTTPS настройте политику {{< gloss "TLS (Transport Layer Security)" >}}TLS{{< /gloss >}} для бэкенда.

{{< tabs >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    backendTLS:
      # A file containing the root certificate to verify.
      # If unset, the system trust bundle will be used.
      root: ./certs/root-cert.pem
      # For mutual TLS, the client certificate to use
      cert: ./certs/cert.pem
      # For mutual TLS, the client certificate key to use.
      key: ./certs/key.pem
      # The server name to use for SNI and certificate verification.
      # hostname: backend.internal.example.com
      # If set, hostname verification is disabled
      # insecureHost: true
      # If set, all TLS verification is disabled
      # insecure: true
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
- backends:
  - host: localhost:8443
    policies:
      backendTLS:
        # A file containing the root certificate to verify.
        # If unset, the system trust bundle will be used.
        root: ./certs/root-cert.pem
        # For mutual TLS, the client certificate to use
        cert: ./certs/cert.pem
        # For mutual TLS, the client certificate key to use.
        key: ./certs/key.pem
        # The server name to use for SNI and certificate verification.
        # hostname: backend.internal.example.com
        # If set, hostname verification is disabled
        # insecureHost: true
        # If set, all TLS verification is disabled
        # insecure: true
```
{{< /tab >}}
{{< /tabs >}}

Политика `backendTLS` поддерживает следующие поля.

| Поле | Описание |
|-------|-------------|
| `root` | Путь к файлу корневого сертификата для проверки сертификата бэкенда. Если не задан, agentgateway использует системное хранилище доверенных сертификатов. Указанный файл заменяет системный набор для этого бэкенда. Сертификат публичного центра будет отклонён, если его нет и в этом файле. |
| `cert` | Путь к сертификату клиента для взаимной аутентификации TLS. |
| `key` | Путь к закрытому ключу сертификата клиента для взаимной аутентификации TLS. |
| `hostname` | Имя сервера, которое agentgateway отправляет в SNI и с которым сверяет сертификат бэкенда. Если поле не задано, используется имя хоста, к которому устанавливается подключение. |
| `subjectAltNames` | Имена, принимаемые вместо `hostname`. Достаточно, чтобы сертификат был действителен для одного имени из списка. Значение SNI не меняется. Если бэкенду нужно определённое SNI, задайте также `hostname`. |
| `insecureHost` | При `true` пропускается только проверка имени. Сертификат должен быть подписан доверенным центром из `root` или, если `root` не задан, из системного набора. Подходит, когда имя нельзя перечислить или оно меняется. Сертификаты неизвестных центров по-прежнему отклоняются. Это поле имеет приоритет над `subjectAltNames`. |
| `insecure` | При `true` agentgateway отключает все проверки TLS. |

По умолчанию agentgateway сверяет сертификат бэкенда с именем хоста, к которому подключается. Если сертификат выдан на другое имя, задайте `hostname`.

> [!NOTE]
> Чтобы использовать TLS в пользовательском вебхуке проверки промптов, задайте `target.policies.backendTLS` у цели вебхука. См. [«Настройка политик бэкенда вебхука»]({{< link-hextra path="/documentation/llm/prompt-guards/webhooks/#configure-webhook-backend-policies" >}}).

## Взаимная аутентификация TLS и ротация сертификатов {#mtls-files}

Чтобы подключаться к бэкенду с взаимной аутентификацией TLS (mTLS), укажите файлы сертификата клиента и закрытого ключа в полях `cert` и `key` политики `backendTLS`. В `root` задайте набор сертификатов центра, которым проверяется сертификат сервера бэкенда.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: backend.example.com:443
    policies:
      backendTLS:
        root: /etc/agentgateway/certs/ca.crt
        cert: /etc/agentgateway/certs/tls.crt
        key: /etc/agentgateway/certs/tls.key
```

Agentgateway читает эти файлы при запуске и отслеживает их изменения. При изменении файла конфигурация перечитывается, а новый сертификат используется для новых соединений с бэкендом. Перезапуск не нужен. Это удобно, когда другой процесс, например менеджер сертификатов или вспомогательная программа SPIFFE, обновляет сертификат на диске.

При перечитывании конфигурации agentgateway записывает в журнал имя изменившегося файла.

```
info  state_manager  resource changed, reloading  resource="file:/etc/agentgateway/certs/tls.crt"
info  state_manager  loaded config from File("/etc/agentgateway/config.yaml")
```

Если новые файлы недопустимы, например сертификат имеет другой формат вместо PEM или не соответствует ключу, agentgateway записывает ошибку и продолжает использовать прежнюю конфигурацию.

```
error  state_manager  Failed to reload config: keys may not be consistent: KeyMismatch
```

Если заменять сертификат и ключ отдельными операциями записи, после первой agentgateway может записать эту ошибку, поскольку новый сертификат не соответствует прежнему ключу. После второй операции конфигурация перечитывается успешно.

> [!NOTE]
> Настройка `config.fileAccess` не применяется к файлам, на которые ссылается конфигурация, например к файлам `root`, `cert` и `key`. Agentgateway загружает их при запуске и при изменении.

## Проверка имени бэкенда {#verify-backend-name}

Agentgateway проверяет, что сертификат бэкенда подписан доверенным центром и действителен для нужного имени. По умолчанию используется имя хоста бэкенда, например `localhost` для бэкенда по адресу `localhost:8443`. Если сертификат выдан на другое имя, задайте `hostname`. Agentgateway отправляет это имя в SNI и сверяет с ним сертификат.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8443
    policies:
      backendTLS:
        root: ./certs/root-cert.pem
        # Send this name as the SNI and verify the certificate against this name.
        hostname: backend.example.com
```

Если подключение к бэкенду по имени из сертификата невозможно, задайте `subjectAltNames`. Agentgateway принимает сертификат, действительный для любого имени из этого списка, и не сверяет его с `hostname`. Сертификат, действительный только для `hostname`, отклоняется, если этого имени нет в списке.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8443
    policies:
      backendTLS:
        root: ./certs/root-cert.pem
        # Accept the certificate if the certificate is valid for any of these names.
        subjectAltNames:
        - backend.example.com
        - backend.internal.example.com
```

Если сертификат бэкенда не проходит проверку, agentgateway завершает соединение до отправки запроса и возвращает ответ `503`. Бэкенд не получает запрос.

## Недопустимые настройки TLS бэкенда {#invalid-backend-tls-settings}

Если блок `backendTLS` недопустим, например файл `root` содержит некорректный PEM, agentgateway отклоняет конфигурацию и не отправляет запросы к бэкенду без TLS. При запуске процесс завершается с кодом `1` и ошибкой наподобие `Error: base64 decode error: InvalidCharacter(33)`. При изменении файла работающий agentgateway пишет `Failed to reload config` с описанием ошибки и продолжает использовать прежнюю конфигурацию.
