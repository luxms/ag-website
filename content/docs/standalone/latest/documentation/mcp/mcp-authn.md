---
title: Аутентификация MCP
weight: 30
description: "Настройте аутентификацию OAuth 2.0 и JWT для MCP-серверов."
prev: /mcp/connect
---

Аутентификация MCP защищает MCP-серверы с помощью OAuth 2.0. Agentgateway выступает сервером ресурсов: проверяет токены вашего сервера авторизации, предоставляет метаданные защищённого ресурса для обнаружения MCP-клиентами и учитывает особенности OAuth каждого поддерживаемого провайдера удостоверений.

Справочник политики, включая сценарии прокси сервера авторизации, отдельного сервера ресурсов и сквозной передачи, поддерживаемых провайдеров, режимы аутентификации и проверку утверждений JWT, см. в разделе [Аутентификация MCP]({{< link-hextra path="/documentation/configuration/security/authentication/mcp-authn" >}}).

## Руководства по провайдерам удостоверений {#identity-provider-guides}

Полную настройку с конкретным провайдером удостоверений, включая регистрацию приложения и подключение MCP-клиента, описывают следующие руководства.

{{< cards >}}
  {{< card path="/integrations/auth/auth0" title="Auth0" subtitle="Используйте тенант и API Auth0 как сервер авторизации." >}}
  {{< card path="/integrations/auth/authentik" title="authentik" subtitle="Используйте собственный экземпляр authentik с предварительно зарегистрированным идентификатором клиента." >}}
  {{< card path="/integrations/auth/descope" title="Descope" subtitle="Используйте проект Descope как сервер авторизации." >}}
  {{< card path="/integrations/auth/entra" title="Microsoft Entra ID" subtitle="Используйте регистрацию приложения Entra с адаптацией метаданных и регистрации." >}}
  {{< card path="/integrations/auth/keycloak" title="Keycloak" subtitle="Используйте область Keycloak с проксированием регистрации клиентов." >}}
  {{< card path="/integrations/auth/okta" title="Okta" subtitle="Используйте сервер авторизации организации Okta с явно заданным URL JWKS." >}}
{{< /cards >}}

## Связанные материалы {#related}

{{< cards >}}
  {{< card path="/documentation/mcp/mcp-authz" title="Авторизация MCP" subtitle="Управляйте доступом аутентифицированных клиентов к инструментам и ресурсам." >}}
  {{< card link="https://learncloudnative.com/blog/2026-08-14-7-practical-mcp-policies-agentgateway" title="7 практических политик MCP" subtitle="Статья сообщества с готовыми примерами аутентификации, авторизации и защитных правил." icon="external-link" >}}
{{< /cards >}}
