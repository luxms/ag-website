Для стандартного обмена токенами нужны несколько настроек области: конфиденциальный клиент шлюза с включённым обменом токенами, шлюз в аудитории пользовательского токена, доступная шлюзу аудитория бэкенда и область клиента для ограничения прав обменённого токена. В следующих шагах используется [административный CLI `kcadm.sh`](https://www.keycloak.org/docs/latest/server_admin/#admin-cli) из каталога `bin` дистрибутива Keycloak. Для каждого шага также указана соответствующая настройка в Admin Console.

1. Сохраните URL сервера Keycloak и имя области в переменных окружения и войдите в административный CLI.

   ```sh
   export KEYCLOAK_URL=http://localhost:7080
   export REALM=agentgateway
   kcadm.sh config credentials --server $KEYCLOAK_URL --realm master --user admin
   ```

   При запросе введите пароль администратора, например `admin`.

2. Необязательно: если у вас нет области для проверки обмена, создайте тестовую область и настройте необходимые клиенты и пользователя. В области есть клиент `agent`, выпускающий пользовательские токены, с включёнными direct access grants для получения токена через `curl`, клиент `backend`, представляющий API бэкенда, и пользователь `testuser`. Если вы используете собственную область, замените `agent`, `backend` и пользователя в следующих шагах.

   ```sh
   kcadm.sh create realms -s realm=$REALM -s enabled=true
   kcadm.sh create clients -r $REALM -s clientId=agent -s secret=agent-secret \
     -s publicClient=false -s standardFlowEnabled=false -s directAccessGrantsEnabled=true
   kcadm.sh create clients -r $REALM -s clientId=backend -s publicClient=false -s standardFlowEnabled=false
   kcadm.sh create users -r $REALM -s username=testuser -s enabled=true \
     -s email=testuser@example.com -s emailVerified=true -s firstName=Test -s lastName=User
   kcadm.sh set-password -r $REALM --username testuser --new-password testpass
   ```

3. Создайте конфиденциальный клиент шлюза `agentgateway` с включённым стандартным обменом токенами. В Admin Console включите **Client authentication** и выберите **Standard Token Exchange** в разделе **Capability config** клиента. Шлюз не выполняет вход пользователей, поэтому стандартный поток отключён.

   ```sh
   kcadm.sh create clients -r $REALM -s clientId=agentgateway \
     -s publicClient=false -s standardFlowEnabled=false \
     -s 'attributes."standard.token.exchange.enabled"=true'
   export GATEWAY_ID=$(kcadm.sh get clients -r $REALM -q clientId=agentgateway --fields id --format csv --noquotes)
   export GATEWAY_CLIENT_SECRET=$(kcadm.sh get clients/$GATEWAY_ID/client-secret -r $REALM --fields value --format csv --noquotes)
   ```

4. Укажите шлюз как получателя в пользовательском токене. Keycloak обменивает токен, только если запрашивающий обмен клиент `agentgateway` присутствует в утверждении `aud` токена. Создайте область клиента с сопоставлением аудитории для `agentgateway` и назначьте её областью по умолчанию клиенту `agent`, выпускающему пользовательский токен. В Admin Console это сопоставление типа **Audience**, где **Included Client Audience** задано как `agentgateway`. Теперь токены от `agent` включают `agentgateway` в `aud`.

   ```sh
   SCOPE_ID=$(kcadm.sh create client-scopes -r $REALM -s name=agentgateway-audience \
     -s protocol=openid-connect -s 'attributes."include.in.token.scope"=false' -i)
   kcadm.sh create client-scopes/$SCOPE_ID/protocol-mappers/models -r $REALM \
     -s name=agentgateway-audience -s protocol=openid-connect -s protocolMapper=oidc-audience-mapper \
     -s 'config."included.client.audience"=agentgateway' -s 'config."access.token.claim"=true'
   AGENT_ID=$(kcadm.sh get clients -r $REALM -q clientId=agent --fields id --format csv --noquotes)
   kcadm.sh update clients/$AGENT_ID/default-client-scopes/$SCOPE_ID -r $REALM
   ```

5. Разрешите шлюзу запрашивать токен для бэкенда. Keycloak выпускает обменённый токен только для аудитории, которую клиент шлюза может получать в собственных токенах. Создайте область клиента с сопоставлением аудитории для `backend` и назначьте её областью по умолчанию клиенту `agentgateway`. Этот шаг дополняет шаг 4, относящийся к входящему токену.

   ```sh
   SCOPE_ID=$(kcadm.sh create client-scopes -r $REALM -s name=backend-audience \
     -s protocol=openid-connect -s 'attributes."include.in.token.scope"=false' -i)
   kcadm.sh create client-scopes/$SCOPE_ID/protocol-mappers/models -r $REALM \
     -s name=backend-audience -s protocol=openid-connect -s protocolMapper=oidc-audience-mapper \
     -s 'config."included.client.audience"=backend' -s 'config."access.token.claim"=true'
   kcadm.sh update clients/$GATEWAY_ID/default-client-scopes/$SCOPE_ID -r $REALM
   ```

6. Создайте область клиента, которую шлюз сможет запросить при обмене, например `backend.read`, и назначьте её необязательной областью клиента `agentgateway`. Когда шлюз отправляет область, Keycloak добавляет её в утверждение `scope` обменённого токена. Область ограничивает разрешения обменённого токена: бэкенд может проверить утверждение `scope` и предоставить запросу только доступ на чтение. Конфигурация шлюза в этом руководстве запрашивает `backend.read`.

   ```sh
   SCOPE_ID=$(kcadm.sh create client-scopes -r $REALM -s name=backend.read -s protocol=openid-connect -i)
   kcadm.sh update clients/$GATEWAY_ID/optional-client-scopes/$SCOPE_ID -r $REALM
   ```

7. Получите токен доступа тестового пользователя от клиента `agent` и сохраните его в переменной окружения. Он будет входящим токеном, который реальный клиент отправляет шлюзу. По умолчанию срок действия токенов доступа Keycloak составляет 5 минут, поэтому получите новый токен, если вернётесь к руководству позже.

   ```sh
   export INBOUND_TOKEN=$(curl -s $KEYCLOAK_URL/realms/$REALM/protocol/openid-connect/token \
     -u agent:agent-secret -d grant_type=password \
     -d username=testuser -d password=testpass | jq -r .access_token)
   ```

8. Выполните обмен токена в Keycloak от имени шлюза и декодируйте результат. Этот запрос совпадает с запросом agentgateway и позволяет проверить настройки области до настройки шлюза.

   ```sh
   curl -s $KEYCLOAK_URL/realms/$REALM/protocol/openid-connect/token \
     -u agentgateway:$GATEWAY_CLIENT_SECRET \
     -d grant_type=urn:ietf:params:oauth:grant-type:token-exchange \
     -d subject_token_type=urn:ietf:params:oauth:token-type:access_token \
     -d subject_token=$INBOUND_TOKEN \
     -d audience=backend -d scope=backend.read \
     | jq -r .access_token | cut -d. -f2 \
     | jq -R 'gsub("-";"+") | gsub("_";"/") | . + ("=" * ((4 - (length % 4)) % 4)) | @base64d | fromjson | {aud, azp, sub, scope}'
   ```

   Пример вывода:

   ```json
   {
     "aud": "backend",
     "azp": "agentgateway",
     "sub": "d7386852-9a23-44b2-b8ea-a2d81f73a014",
     "scope": "backend.read profile email"
   }
   ```

   Вывод подтверждает готовность области к работе со шлюзом. Утверждение `aud` равно `backend`, утверждение `azp` равно `agentgateway`, а утверждение `sub` указывает того же пользователя, что и во входящем токене. Утверждение `scope` включает `backend.read` и области по умолчанию клиента `agentgateway`. Если обмен завершается неудачей, Keycloak возвращает ошибку, например `Client is not within the token audience`. Другие ошибки описаны в разделе [Устранение неполадок](#troubleshooting).
