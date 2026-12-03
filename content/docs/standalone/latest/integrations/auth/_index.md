---
title: Аутентификация и идентичность
weight: 10
description: Интегрируйте agentgateway с провайдерами идентификации и системами аутентификации.
---

Agentgateway поддерживает несколько способов аутентификации и интегрируется с популярными провайдерами идентификации.

## Способы аутентификации {#authentication-methods}

Agentgateway поддерживает несколько подходов к аутентификации.

| Способ | Применение | Справка |
|--------|----------|-----------|
| Проверка JWT | Аутентификация API | [Аутентификация JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn" >}}) |
| Аутентификация MCP | Защита серверов MCP с помощью OAuth | [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}) |
| Браузерная аутентификация OIDC | Аутентификация пользователей через браузер | [Браузерная аутентификация OIDC]({{< link-hextra path="/documentation/configuration/security/authentication/oidc" >}}) |
| OAuth2/OIDC (внешняя) | Аутентификация пользователей через прокси | [OAuth2 Proxy]({{< link-hextra path="/integrations/auth/oauth2-proxy" >}}) |
| Внешняя авторизация | Собственные сервисы аутентификации | [Внешняя авторизация]({{< link-hextra path="/documentation/configuration/security/authorization/external-authz" >}}) |
| Tailscale | Сети с нулевым доверием | [Tailscale]({{< link-hextra path="/integrations/auth/tailscale" >}}) |

## Провайдеры идентификации {#identity-providers}

Agentgateway содержит встроенные провайдеры аутентификации MCP для перечисленных ниже провайдеров идентификации. Каждый из них адаптирует agentgateway к особенностям OAuth соответствующего сервера авторизации: например, к месту публикации ключей подписи и поддержке динамической регистрации клиентов.
