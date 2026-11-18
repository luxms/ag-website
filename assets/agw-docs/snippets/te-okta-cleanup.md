{{< tabs >}}
{{% tab name="Консоль администратора" %}}
В Okta Admin Console удалите созданные ресурсы: политику аутентификации `agentgateway-test-password-only`, сервер авторизации `agentgateway-backend`, приложения `agentgateway` и `agentgateway-test-client` и тестового пользователя. Перед удалением деактивируйте каждое приложение и пользователя.
{{% /tab %}}
{{% tab name="API Okta" %}}
Удалите созданные ресурсы Okta. Okta удаляет только деактивированные приложения, пользователей и серверы авторизации, поэтому каждый ресурс сначала деактивируется. Каждая команда удаления возвращает `204`.

```sh
for APP_ID in $GATEWAY_APP_ID $TEST_APP_ID; do
  curl -s -o /dev/null -X POST https://$OKTA_DOMAIN/api/v1/apps/$APP_ID/lifecycle/deactivate \
    -H "Authorization: SSWS $OKTA_API_TOKEN"
  curl -s -X DELETE https://$OKTA_DOMAIN/api/v1/apps/$APP_ID \
    -H "Authorization: SSWS $OKTA_API_TOKEN" -w "%{http_code}\n"
done
curl -s -X DELETE https://$OKTA_DOMAIN/api/v1/policies/$AUTHN_POLICY_ID \
  -H "Authorization: SSWS $OKTA_API_TOKEN" -w "%{http_code}\n"
curl -s -o /dev/null -X POST "https://$OKTA_DOMAIN/api/v1/users/$TEST_USER_ID/lifecycle/deactivate?sendEmail=false" \
  -H "Authorization: SSWS $OKTA_API_TOKEN"
curl -s -X DELETE https://$OKTA_DOMAIN/api/v1/users/$TEST_USER_ID \
  -H "Authorization: SSWS $OKTA_API_TOKEN" -w "%{http_code}\n"
curl -s -o /dev/null -X POST https://$OKTA_DOMAIN/api/v1/authorizationServers/$AUTH_SERVER_ID/lifecycle/deactivate \
  -H "Authorization: SSWS $OKTA_API_TOKEN"
curl -s -X DELETE https://$OKTA_DOMAIN/api/v1/authorizationServers/$AUTH_SERVER_ID \
  -H "Authorization: SSWS $OKTA_API_TOKEN" -w "%{http_code}\n"
```

Если токен API больше не нужен, отзовите его в Okta Admin Console в разделе **Security** > **API** > **Tokens**.
{{% /tab %}}
{{< /tabs >}}
