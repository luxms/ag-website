---
title: Tailscale
weight: 30
description: Аутентифицируйте пользователей по удостоверению Tailscale для доступа к серверам MCP по модели нулевого доверия.
---

Agentgateway может интегрироваться с [Tailscale](https://tailscale.com/) для аутентификации пользователей по удостоверению Tailscale, обеспечивая доступ к серверам MCP по модели нулевого доверия. Agentgateway использует политику [внешней авторизации (`extAuthz`)]({{< link-hextra path="/documentation/configuration/security/authorization/external-authz" >}}) для вызова API `whois` локальной службы Tailscale и определения пользователя каждого соединения.

## Как это работает {#how-it-works}

1. Клиент подключается со своего IP-адреса Tailscale (`100.x.x.x`).
2. Agentgateway вызывает локальный API `whois` Tailscale с IP-адресом источника.
3. Tailscale возвращает сведения об узле и пользователе.
4. Agentgateway разрешает или отклоняет запрос и записывает удостоверение в журнал.

## Перед началом работы {#before-you-begin}

- [Установите agentgateway]({{< link-hextra path="/documentation/quickstart/" >}}).
- [Установите Tailscale](https://tailscale.com/download) и подключите его к своей сети tailnet.
- Подготовьте другое устройство в tailnet для проверки или используйте ту же машину через её IP-адрес Tailscale.

## Шаг 1: Убедитесь, что Tailscale работает {#step-1-verify-that-tailscale-is-running}

1. Убедитесь, что Tailscale подключён. В списке должна отображаться ваша машина с IP-адресом `100.x.x.x`.

   ```bash
   tailscale status
   ```

2. Запишите свой IP-адрес Tailscale. Позже вы используете его для проверки доступа.

   ```bash
   tailscale ip -4
   ```

## Шаг 2: Настройте и запустите agentgateway {#step-2-configure-and-start-agentgateway}

1. Создайте файл `config.yaml`. Конфигурация использует политику `extAuthz` для вызова локального API `whois` службы Tailscale с IP-адресом источника каждого запроса, затем извлекает из ответа имя узла и адрес электронной почты пользователя. Путь сокета службы Tailscale зависит от платформы.

   {{< tabs >}}
   {{% tab name="Linux" %}}
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     accessLog:
       add:
         tailscale.node: extauthz.tailscaleNode
         tailscale.email: extauthz.tailscaleEmail

   gateways:
     default:
       port: 3000
       protocol: HTTP
   routes:
   - name: application
     backends:
     - mcp:
         targets:
         - name: everything
           stdio:
             cmd: npx
             args: ["@modelcontextprotocol/server-everything"]
     policies:
       cors:
         allowOrigins: ["*"]
         allowHeaders: ["*"]
         exposeHeaders: ["Mcp-Session-Id"]
       extAuthz:
         host: unix:/run/tailscale/tailscaled.sock
         protocol:
           http:
             path: |
               "/localapi/v0/whois?addr=" + source.address
             addRequestHeaders:
               :authority: '"local-tailscaled.sock"'
             metadata:
               tailscaleNode: json(response.body).Node.Name
               tailscaleEmail: json(response.body).UserProfile.LoginName
   ```
   {{% /tab %}}
   {{% tab name="macOS" %}}
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     accessLog:
       add:
         tailscale.node: extauthz.tailscaleNode
         tailscale.email: extauthz.tailscaleEmail

   gateways:
     default:
       port: 3000
       protocol: HTTP
   routes:
   - name: application
     backends:
     - mcp:
         targets:
         - name: everything
           stdio:
             cmd: npx
             args: ["@modelcontextprotocol/server-everything"]
     policies:
       cors:
         allowOrigins: ["*"]
         allowHeaders: ["*"]
         exposeHeaders: ["Mcp-Session-Id"]
       extAuthz:
         host: unix:/var/run/tailscale/tailscaled.sock
         protocol:
           http:
             path: |
               "/localapi/v0/whois?addr=" + source.address
             addRequestHeaders:
               :authority: '"local-tailscaled.sock"'
             metadata:
               tailscaleNode: json(response.body).Node.Name
               tailscaleEmail: json(response.body).UserProfile.LoginName
   ```
   {{% /tab %}}
   {{< /tabs >}}

   {{< reuse "agw-docs/snippets/review-table.md" >}}

   | Настройка | Описание |
   |---------|-------------|
   | `frontendPolicies.accessLog.add` | Добавляет удостоверение Tailscale в журналы доступа. |
   | `extAuthz.host` | Путь Unix-сокета службы Tailscale. |
   | `extAuthz.protocol.http.path` | Выражение CEL, вызывающее API `whois` Tailscale с IP-адресом источника клиента. |
   | `addRequestHeaders.:authority` | Имя хоста, необходимое локальному API Tailscale. |
   | `metadata.tailscaleNode` | Извлекает имя машины из ответа Tailscale. |
   | `metadata.tailscaleEmail` | Извлекает адрес электронной почты пользователя из ответа Tailscale. |

   Значение `extAuthz.host` — путь локального сокета службы Tailscale, зависящий от платформы. Используйте путь для платформы, на которой работает agentgateway.

   | Платформа | Путь сокета |
   |----------|-------------|
   | Linux | `/run/tailscale/tailscaled.sock` |
   | macOS | `/var/run/tailscale/tailscaled.sock` |
   | Windows | Именованный канал (не поддерживается через Unix-сокет) |

   > [!NOTE]
   > В большинстве систем Linux `/var/run` — символическая ссылка на `/run`, поэтому `/var/run/tailscale/tailscaled.sock` и `/run/tailscale/tailscaled.sock` указывают на один сокет.

2. Запустите agentgateway.

   ```bash
   agentgateway -f config.yaml
   ```

   Пример вывода:

   ```
   info  state_manager  loaded config from File("config.yaml")
   info  app            serving UI at http://localhost:15000/ui
   info  proxy::gateway started bind  bind="bind/3000"
   ```

## Шаг 3: Проверьте аутентификацию {#step-3-test-the-authentication}

1. Отправьте запрос с localhost. Поскольку у localhost нет удостоверения Tailscale, запрос отклоняется с ответом `403 Forbidden`.

   ```bash
   curl -i http://localhost:3000/mcp
   ```

   Пример вывода:

   ```
   HTTP/1.1 403 Forbidden
   authorization failed
   ```

2. Отправьте запрос через свой IP-адрес Tailscale. Запрос проходит аутентификацию и достигает сервера MCP, который возвращает `406 Not Acceptable`, поскольку запрос не содержит обязательного заголовка `text/event-stream`.

   ```bash
   TAILSCALE_IP=$(tailscale ip -4)
   curl -i http://$TAILSCALE_IP:3000/mcp
   ```

   Пример вывода:

   ```
   HTTP/1.1 406 Not Acceptable
   client must accept text/event-stream
   ```

3. Отправьте полный запрос MCP через свой IP-адрес Tailscale с обязательными заголовками.

   ```bash
   TAILSCALE_IP=$(tailscale ip -4)
   curl -X POST "http://$TAILSCALE_IP:3000/mcp" \
     -H "Content-Type: application/json" \
     -H "Accept: text/event-stream" \
     -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}},"id":1}'
   ```

4. Проверьте журналы agentgateway. После успешного запроса в настроенных полях журнала доступа отображается удостоверение Tailscale.

   ```
   info request ... tailscale.node="your-machine-name" tailscale.email="you@example.com"
   ```

<!--
## Troubleshooting

**`authorization failed` for Tailscale IPs**: Check that the Tailscale socket exists and is accessible at the path in your configuration.

```bash
# Linux
ls -la /run/tailscale/tailscaled.sock

# macOS
ls -la /var/run/tailscale/tailscaled.sock
```

**`no match for IP:port` in the Tailscale response**: The connecting IP address is not recognized by Tailscale. Make sure that you connect through a Tailscale IP address, not localhost or a LAN IP address.
-->

## Дополнительные сведения {#learn-more}

{{< cards >}}
  {{< card path="/documentation/configuration/security/authorization/external-authz" title="Внешняя авторизация" subtitle="Справочник конфигурации ExtAuthz" >}}
  {{< card path="/documentation/configuration/security/" title="Настройка безопасности" subtitle="Все параметры безопасности" >}}
  {{< card link="https://github.com/agentgateway/agentgateway/tree/v1.8.0/examples/traffic-tailscale-auth" title="Пример traffic-tailscale-auth" subtitle="Пример конфигурации agentgateway для защиты обычного HTTP-бэкенда" >}}
{{< /cards >}}
