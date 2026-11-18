## Настройка аутентификации в бэкенде {#configure-backend-authentication}

В автономном исполняемом файле аутентификация в бэкенде задаётся политикой `backendAuth`. Назначьте её одному бэкенду или маршруту, чтобы она охватывала все бэкенды маршрута.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: backend.example.com:443
    policies:
      backendAuth:
        key:
          value: $MY_API_KEY
```

| Место настройки | Поле |
| -- | -- |
| Один бэкенд | `routes[].backends[].policies.backendAuth` |
| Все бэкенды маршрута | `routes[].policies.backendAuth` |
| Упрощённый стиль MCP | `mcp.policies.backendAuth` |
| Одна модель в упрощённом стиле LLM | `llm.models[].auth` |

> [!NOTE]
> Упрощённый стиль LLM — единственное исключение в названии поля. Модель задаёт `auth`, а не `backendAuth`, с теми же настройками. Поля `llm.policies.backendAuth` нет: этот список политик обрабатывает входящие запросы до выбора модели, поэтому agentgateway отклоняет в нём запись `backendAuth`.

О выборе политики, заданной на нескольких уровнях, см. [Точки применения]({{< link-hextra path="/documentation/configuration/policies/attachment/" >}}).

## Далее {#next}

Каждому методу посвящена отдельная страница.

| Метод | Страница |
| -- | -- |
| Статические ключи, сквозная передача и дополнительные учётные данные | [Статические ключи и сквозная передача]({{< link-hextra path="/documentation/configuration/security/backend-authn/key/" >}}) |
| AWS, Azure, Google Cloud и GitHub Copilot | [Учётные данные облачных провайдеров]({{< link-hextra path="/documentation/configuration/security/backend-authn/providers/" >}}) |
| Подписанный JWT | [Подписанный JWT]({{< link-hextra path="/documentation/configuration/security/backend-authn/jwt-sign/" >}}) |
| Обмен токенами OAuth | [Обмен токенами OAuth]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/standard/" >}}) |
| Cross App Access | [Cross App Access]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/cross-app-access/" >}}) |

Об аутентификации клиента см. {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Аутентификация JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Аутентификация JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}}, {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Аутентификация по API-ключу]({{< link-hextra path="/documentation/configuration/security/authentication/apikey-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Аутентификация по API-ключу]({{< link-hextra path="/documentation/configuration/security/apikey-authn/" >}}){{< /version >}} и {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Базовая аутентификация]({{< link-hextra path="/documentation/configuration/security/authentication/basic-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Базовая аутентификация]({{< link-hextra path="/documentation/configuration/security/basic-authn/" >}}){{< /version >}}. Об управлении доступом вызывающих клиентов см. {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Авторизация HTTP]({{< link-hextra path="/documentation/configuration/security/authorization/http-authz/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Авторизация HTTP]({{< link-hextra path="/documentation/configuration/security/http-authz/" >}}){{< /version >}} и {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Авторизация MCP]({{< link-hextra path="/documentation/configuration/security/authorization/mcp-authz/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Авторизация MCP]({{< link-hextra path="/documentation/configuration/security/mcp-authz/" >}}){{< /version >}}.

{{< reuse "agw-docs/pages/security/backend-authn-mode-differences.md" >}}
