Создайте пользовательский сервер авторизации для бэкенда, приложение API Services для шлюза, а также тестовое приложение и пользователя для получения входящего токена. Эти ресурсы можно создать в Okta Admin Console или скриптом через API управления Okta.

{{< tabs >}}
{{% tab name="Консоль администратора" %}}

1. Откройте Okta Admin Console. Войдите в организацию Okta, например `https://<your-org>.okta.com`, и нажмите **Admin** в правом верхнем углу. Можно также сразу перейти по URL Admin Console: `https://<your-org>-admin.okta.com`.

2. Сохраните домен Okta в переменной окружения без схемы `https://` и суффикса `-admin` из URL Admin Console.

   ```sh
   export OKTA_DOMAIN=<your-org>.okta.com
   ```

3. Создайте пользовательский сервер авторизации для бэкенда. Перейдите в **Security** > **API** > **Authorization Servers** и нажмите **Add Authorization Server**.
   * **Name**: `agentgateway-backend`
   * **Audience**: `api://agentgateway-backend`. Okta задаёт это значение в утверждении `aud` токенов, выпускаемых сервером.

   Okta показывает URL издателя нового сервера в формате `https://<your-org>.okta.com/oauth2/<id>`. Сохраните идентификатор в конце URL.

   ```sh
   export AUTH_SERVER_ID=<authorization-server-id>
   ```

4. На вкладке **Scopes** сервера авторизации нажмите **Add Scope** и создайте область доступа с именем `backend.read`. Шлюз запрашивает её при обмене, чтобы обменённый токен предоставлял бэкенду только доступ на чтение. Для применения этого ограничения бэкенд может проверять утверждение `scp` токена. Обменённый токен может содержать только области доступа, существующие на сервере авторизации.

5. Создайте приложение API Services, от имени которого будет аутентифицироваться шлюз. Перейдите в **Applications** > **Applications**, нажмите **Create App Integration**, выберите **API Services** и назовите приложение `agentgateway`.
   1. В разделе **General Settings** нажмите **Edit**. В разделе **Grant type** раскройте **Advanced**, выберите **Token Exchange** и сохраните изменения. Оставьте **Client Credentials** выбранным: Okta требует его для приложения API Services.
   2. В разделе **Client Credentials** оставьте **Client secret** методом аутентификации клиента. Скопируйте идентификатор и секрет клиента и сохраните их в переменных окружения.

   ```sh
   export GATEWAY_CLIENT_ID=<agentgateway-client-id>
   export GATEWAY_CLIENT_SECRET=<agentgateway-client-secret>
   ```

6. Создайте тестовое приложение, получающее токен доступа пользователя, как агент или веб-приложение в рабочей среде. Нажмите **Create App Integration**, выберите **OIDC - OpenID Connect** и **Native Application**, назовите приложение `agentgateway-test-client`.
   1. В разделе **Grant type** выберите **Resource Owner Password** в дополнение к **Authorization Code**. Здесь для получения пользовательского токена через `curl` используется предоставление по паролю. В рабочей среде используйте поток authorization code с PKCE.
   2. В разделе **Assignments** выберите **Skip group assignment for now** и сохраните изменения.
   3. Скопируйте идентификатор клиента и сохраните его в переменной окружения. У нативного приложения нет секрета клиента.

   ```sh
   export TEST_CLIENT_ID=<agentgateway-test-client-client-id>
   ```

7. Создайте на сервере авторизации политику доступа, позволяющую обоим приложениям получать токены. Вернитесь в **Security** > **API** > **Authorization Servers**, выберите `agentgateway-backend` и на вкладке **Access Policies** нажмите **Add New Access Policy**.
   1. Назовите политику `agentgateway`. Для **Assign to** выберите **The following clients**, добавьте `agentgateway` и `agentgateway-test-client` и создайте политику.
   2. Нажмите **Add rule** и назовите правило `agentgateway`. В **Grant type is** выберите **Resource Owner Password**, а в **Advanced** — **Token Exchange**. Оставьте значения по умолчанию для любого пользователя и любой области доступа и создайте правило.

8. Создайте тестового пользователя. Перейдите в **Directory** > **People** и нажмите **Add person**. Введите имя и имя пользователя, например `testuser@example.com`, выберите **I will set password**, введите пароль и снимите флажок **User must change password on first login**. Затем назначьте пользователю приложение `agentgateway-test-client`: перейдите в **Applications** > **Applications** > `agentgateway-test-client` > **Assignments**, нажмите **Assign** > **Assign to People** и назначьте пользователя.

   ```sh
   export OKTA_USERNAME=testuser@example.com
   export OKTA_PASSWORD='<password>'
   ```

9. Разрешите тестовому пользователю входить в тестовое приложение только с паролем. По умолчанию Okta требует два фактора для входа в приложение и отклоняет предоставление по паролю. Перейдите в **Security** > **Authentication Policies**, нажмите **Add a policy** и назовите её `agentgateway-test-password-only`. Добавьте правило для тестового пользователя и задайте **User must authenticate with** как **Password / IdP**. Затем на вкладке **Applications** политики добавьте `agentgateway-test-client`. Используйте эту политику только для тестирования.

{{% /tab %}}
{{% tab name="API Okta" %}}
1. Откройте Okta Admin Console. Войдите в организацию Okta, например `https://<your-org>.okta.com`, и нажмите **Admin** в правом верхнем углу. Можно также сразу перейти по URL Admin Console: `https://<your-org>-admin.okta.com`.

2. Создайте токен API для [API управления Okta](https://developer.okta.com/docs/api/). Перейдите в **Security** > **API** > **Tokens** и нажмите **Create token**. Токен API получает права создавшего его администратора, поэтому создавайте его от имени суперадминистратора, способного управлять серверами авторизации, приложениями, пользователями и политиками аутентификации. Okta показывает значение токена только один раз.

3. Сохраните домен Okta и токен API в переменных окружения. Используйте домен без схемы `https://` и суффикса `-admin` из URL Admin Console.

   ```sh
   export OKTA_DOMAIN=<your-org>.okta.com
   export OKTA_API_TOKEN=<api-token>
   ```

4. Создайте пользовательский сервер авторизации для бэкенда и сохраните его идентификатор. Okta задаёт аудиторию `api://agentgateway-backend` как утверждение `aud` токенов, выпускаемых сервером.

   ```sh
   export AUTH_SERVER_ID=$(curl -s -X POST https://$OKTA_DOMAIN/api/v1/authorizationServers \
     -H "Authorization: SSWS $OKTA_API_TOKEN" -H "Content-Type: application/json" \
     -d '{
       "name": "agentgateway-backend",
       "description": "Backend for agentgateway token exchange",
       "audiences": ["api://agentgateway-backend"]
     }' | jq -r .id)
   echo $AUTH_SERVER_ID
   ```

   Пример вывода:

   ```console
   abc123...
   ```

5. Создайте на сервере авторизации область доступа `backend.read`. Шлюз запрашивает её при обмене, чтобы обменённый токен предоставлял бэкенду только доступ на чтение. Для применения этого ограничения бэкенд может проверять утверждение `scp` токена. Обменённый токен может содержать только области доступа, существующие на сервере авторизации.

   ```sh
   curl -s -X POST https://$OKTA_DOMAIN/api/v1/authorizationServers/$AUTH_SERVER_ID/scopes \
     -H "Authorization: SSWS $OKTA_API_TOKEN" -H "Content-Type: application/json" \
     -d '{"name": "backend.read", "description": "Read access to the backend"}' | jq '{id, name}'
   ```

   Пример вывода:

   ```json
   {
     "id": "abc123",
     "name": "backend.read"
   }
   ```

6. Создайте приложение API Services, от имени которого аутентифицируется шлюз, и сохраните идентификатор приложения, идентификатор и секрет клиента. Приложение имеет тип предоставления Token Exchange и тип Client Credentials, обязательный для API Services в Okta. Оно аутентифицируется с помощью секрета клиента.

   ```sh
   GATEWAY_APP=$(curl -s -X POST https://$OKTA_DOMAIN/api/v1/apps \
     -H "Authorization: SSWS $OKTA_API_TOKEN" -H "Content-Type: application/json" \
     -d '{
       "name": "oidc_client",
       "label": "agentgateway",
       "signOnMode": "OPENID_CONNECT",
       "credentials": {"oauthClient": {"token_endpoint_auth_method": "client_secret_basic"}},
       "settings": {"oauthClient": {
         "application_type": "service",
         "grant_types": ["client_credentials", "urn:ietf:params:oauth:grant-type:token-exchange"],
         "response_types": ["token"]
       }}
     }')
   export GATEWAY_APP_ID=$(echo "$GATEWAY_APP" | jq -r .id)
   export GATEWAY_CLIENT_ID=$(echo "$GATEWAY_APP" | jq -r .credentials.oauthClient.client_id)
   export GATEWAY_CLIENT_SECRET=$(echo "$GATEWAY_APP" | jq -r .credentials.oauthClient.client_secret)
   echo $GATEWAY_CLIENT_ID
   ```

   Пример вывода:

   ```console
   abc123...
   ```

7. Создайте тестовое приложение, получающее токен доступа пользователя, как агент или веб-приложение в рабочей среде, и сохраните идентификаторы приложения и клиента. Нативное приложение имеет тип предоставления Resource Owner Password, чтобы в этом руководстве можно было получить пользовательский токен через `curl`. В рабочей среде используйте поток authorization code с PKCE. У нативного приложения нет секрета клиента.

   ```sh
   TEST_APP=$(curl -s -X POST https://$OKTA_DOMAIN/api/v1/apps \
     -H "Authorization: SSWS $OKTA_API_TOKEN" -H "Content-Type: application/json" \
     -d '{
       "name": "oidc_client",
       "label": "agentgateway-test-client",
       "signOnMode": "OPENID_CONNECT",
       "credentials": {"oauthClient": {"token_endpoint_auth_method": "none"}},
       "settings": {"oauthClient": {
         "application_type": "native",
         "grant_types": ["authorization_code", "password"],
         "response_types": ["code"],
         "redirect_uris": ["com.example.agentgateway:/callback"]
       }}
     }')
   export TEST_APP_ID=$(echo "$TEST_APP" | jq -r .id)
   export TEST_CLIENT_ID=$(echo "$TEST_APP" | jq -r .credentials.oauthClient.client_id)
   echo $TEST_CLIENT_ID
   ```

   Пример вывода:

   ```console
   abc123...
   ```

8. Создайте на сервере авторизации политику доступа, позволяющую обоим приложениям получать токены. Затем добавьте правило, разрешающее типы предоставления Resource Owner Password и Token Exchange для любого пользователя и любой области доступа.

   ```sh
   ACCESS_POLICY_ID=$(curl -s -X POST https://$OKTA_DOMAIN/api/v1/authorizationServers/$AUTH_SERVER_ID/policies \
     -H "Authorization: SSWS $OKTA_API_TOKEN" -H "Content-Type: application/json" \
     -d @- <<EOF | jq -r .id
   {
     "type": "OAUTH_AUTHORIZATION_POLICY",
     "name": "agentgateway",
     "description": "agentgateway token exchange",
     "priority": 1,
     "conditions": {"clients": {"include": ["$GATEWAY_CLIENT_ID", "$TEST_CLIENT_ID"]}}
   }
   EOF
   )
   curl -s -X POST https://$OKTA_DOMAIN/api/v1/authorizationServers/$AUTH_SERVER_ID/policies/$ACCESS_POLICY_ID/rules \
     -H "Authorization: SSWS $OKTA_API_TOKEN" -H "Content-Type: application/json" \
     -d '{
       "type": "RESOURCE_ACCESS",
       "name": "agentgateway",
       "priority": 1,
       "conditions": {
         "people": {"groups": {"include": ["EVERYONE"]}},
         "grantTypes": {"include": ["password", "urn:ietf:params:oauth:grant-type:token-exchange"]},
         "scopes": {"include": ["*"]}
       }
     }' | jq '{name, status, grantTypes: .conditions.grantTypes.include}'
   ```

   Пример вывода:

   ```json
   {
     "name": "agentgateway",
     "status": "ACTIVE",
     "grantTypes": [
       "password",
       "urn:ietf:params:oauth:grant-type:token-exchange"
     ]
   }
   ```

9. Создайте и активируйте тестового пользователя и назначьте ему тестовое приложение.
   
   > [!NOTE]
   > Замените образец `Password1` в следующем примере паролем, соответствующим парольной политике организации. По умолчанию пароль должен содержать не менее 8 символов, включая строчную букву, прописную букву и цифру, и не должен включать части имени пользователя.

   ```sh
   export OKTA_USERNAME=testuser@example.com
   export OKTA_PASSWORD='Password1'
   export TEST_USER_ID=$(curl -s -X POST "https://$OKTA_DOMAIN/api/v1/users?activate=true" \
     -H "Authorization: SSWS $OKTA_API_TOKEN" -H "Content-Type: application/json" \
     -d @- <<EOF | jq -r .id
   {
     "profile": {"firstName": "Test", "lastName": "User", "email": "$OKTA_USERNAME", "login": "$OKTA_USERNAME"},
     "credentials": {"password": {"value": "$OKTA_PASSWORD"}}
   }
   EOF
   )
   curl -s -X POST https://$OKTA_DOMAIN/api/v1/apps/$TEST_APP_ID/users \
     -H "Authorization: SSWS $OKTA_API_TOKEN" -H "Content-Type: application/json" \
     -d "{\"id\": \"$TEST_USER_ID\"}" | jq '{id, status}'
   ```

   Пример вывода:

   ```json
   {
     "id": "123abc",
     "status": "ACTIVE"
   }
   ```

   Если переменная `TEST_USER_ID` равна `null`, пароль не соответствует парольной политике. Выполните команду `curl` без `| jq -r .id`, чтобы увидеть ошибку.

10. Разрешите тестовому пользователю входить в тестовое приложение только с паролем. По умолчанию Okta требует два фактора для входа в приложение и отклоняет предоставление по паролю. Создайте политику аутентификации с правилом входа только по паролю для тестового пользователя и назначьте её тестовому приложению. Используйте эту политику только для тестирования.

    ```sh
    export AUTHN_POLICY_ID=$(curl -s -X POST https://$OKTA_DOMAIN/api/v1/policies \
      -H "Authorization: SSWS $OKTA_API_TOKEN" -H "Content-Type: application/json" \
      -d '{"type": "ACCESS_POLICY", "name": "agentgateway-test-password-only", "description": "Testing only"}' \
      | jq -r .id)
    curl -s -X POST https://$OKTA_DOMAIN/api/v1/policies/$AUTHN_POLICY_ID/rules \
      -H "Authorization: SSWS $OKTA_API_TOKEN" -H "Content-Type: application/json" \
      -d @- <<EOF | jq '{name, status}'
    {
      "type": "ACCESS_POLICY",
      "name": "password-only",
      "priority": 1,
      "conditions": {"people": {"users": {"include": ["$TEST_USER_ID"]}}},
      "actions": {"appSignOn": {
        "access": "ALLOW",
        "verificationMethod": {
          "type": "ASSURANCE",
          "factorMode": "1FA",
          "constraints": [{"knowledge": {"types": ["password"]}}]
        }
      }}
    }
    EOF
    curl -s -X PUT https://$OKTA_DOMAIN/api/v1/apps/$TEST_APP_ID/policies/$AUTHN_POLICY_ID \
      -H "Authorization: SSWS $OKTA_API_TOKEN" -w "%{http_code}\n"
    ```

    Последняя команда возвращает `204`, когда Okta назначает политику приложению.

    Пример вывода:

    ```json
    {
      "name": "password-only",
      "status": "ACTIVE"
    }
    204
    ```

{{% /tab %}}
{{< /tabs >}}
