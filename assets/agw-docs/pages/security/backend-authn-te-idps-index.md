Обменивайте токены на конечной точке конкретного провайдера удостоверений (IdP).

## О провайдерах {#about}

Большинство IdP реализуют одни и те же виды разрешений для обмена токенами, поэтому все настраиваются общим методом `oauthTokenExchange`. Различаются детали: конечная точка токенов и её путь, принимаемые типы токенов, способ аутентификации шлюза в IdP и параметры провайдера. Руководства этого раздела показывают настройки конкретного IdP и порядок подготовки на его стороне.

Для обмена на сервере авторизации, не описанном в этом разделе, начните с руководства {{% conditional-text exclude-if="standalone" %}}[Стандартный обмен токенами]({{< link-hextra path="/documentation/security/backend-authn/token-exchange/standard/" >}}) или [Разрешение JWT bearer]({{< link-hextra path="/documentation/security/backend-authn/token-exchange/jwt-bearer/" >}}){{% /conditional-text %}}{{% conditional-text include-if="standalone" %}}[Стандартный обмен токенами]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/standard/" >}}) или [Разрешение JWT bearer]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/jwt-bearer/" >}}){{% /conditional-text %}} и проверьте поддержку разрешений сервером.

## Провайдеры удостоверений {#providers}

{{< conditional-text exclude-if="standalone" >}}
| Провайдер удостоверений | Разрешение | Аутентификация клиента | Руководство |
| -- | -- | -- | -- |
| Google Cloud Security Token Service с Workload Identity Federation | Обмен токенами (RFC 8693) | Не требуется | [Google Cloud]({{< link-hextra path="/documentation/security/backend-authn/token-exchange/idps/google/" >}}) |
| Пользовательский сервер авторизации Okta, обмен токенами on-behalf-of | Обмен токенами (RFC 8693) | Секрет клиента | [Okta]({{< link-hextra path="/documentation/security/backend-authn/token-exchange/idps/okta/" >}}) |
| Keycloak 26.2 и новее, стандартный обмен токенами | Обмен токенами (RFC 8693) | Секрет клиента | [Keycloak]({{< link-hextra path="/documentation/security/backend-authn/token-exchange/idps/keycloak/" >}}) |
| Microsoft Entra ID, поток on-behalf-of | JWT bearer (RFC 7523), с `requested_token_use=on_behalf_of` | Секрет клиента или сертификат | [Microsoft Entra on-behalf-of]({{< link-hextra path="/documentation/security/backend-authn/token-exchange/jwt-bearer/#entra-obo" >}}) |
{{< /conditional-text >}}
{{< conditional-text include-if="standalone" >}}
| Провайдер удостоверений | Разрешение | Аутентификация клиента | Руководство |
| -- | -- | -- | -- |
| Google Cloud Security Token Service с Workload Identity Federation | Обмен токенами (RFC 8693) | Не требуется | [Google Cloud]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/idps/google/" >}}) |
| Пользовательский сервер авторизации Okta, обмен токенами on-behalf-of | Обмен токенами (RFC 8693) | Секрет клиента | [Okta]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/idps/okta/" >}}) |
| Keycloak 26.2 и новее, стандартный обмен токенами | Обмен токенами (RFC 8693) | Секрет клиента | [Keycloak]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/idps/keycloak/" >}}) |
| Microsoft Entra ID, поток on-behalf-of | JWT bearer (RFC 7523), с `requested_token_use=on_behalf_of` | Секрет клиента или сертификат | [Microsoft Entra on-behalf-of]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/jwt-bearer/#entra-obo" >}}) |
{{< /conditional-text >}}
