1. Получите токен доступа тестового пользователя от пользовательского сервера авторизации и сохраните его в переменной окружения. Тестовое приложение запрашивает только область доступа `openid`, поэтому токен пока не предоставляет доступ к бэкенду. По умолчанию срок действия токенов доступа Okta составляет 1 час, поэтому получите новый токен, если вернётесь к руководству позже.

   ```sh
   export INBOUND_TOKEN=$(curl -s https://$OKTA_DOMAIN/oauth2/$AUTH_SERVER_ID/v1/token \
     -d grant_type=password -d client_id=$TEST_CLIENT_ID \
     --data-urlencode username=$OKTA_USERNAME \
     --data-urlencode password=$OKTA_PASSWORD \
     -d scope=openid | jq -r .access_token)
   ```

2. Декодируйте полезную нагрузку токена. Утверждение `cid` содержит идентификатор клиента тестового приложения, а утверждение `scp` — только `openid`.

   ```sh
   echo "$INBOUND_TOKEN" | cut -d. -f2 | jq -R 'gsub("-";"+") | gsub("_";"/") | . + ("=" * ((4 - (length % 4)) % 4)) | @base64d | fromjson | {iss, aud, sub, cid, scp}'
   ```

   Пример вывода:

   ```json
   {
     "iss": "https://integrator-1234567.okta.com/oauth2/aus1a2b3c4d5e6f7g8h9",
     "aud": "api://agentgateway-backend",
     "sub": "testuser@example.com",
     "cid": "0oa1test2client3id4h9",
     "scp": [
       "openid"
     ]
   }
   ```
