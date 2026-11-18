1. Задайте переменную окружения `OIDC_COOKIE_SECRET`. Agentgateway использует её для шифрования cookie сессии при настроенной политике `oidc` и отказывается запускаться без неё. Это ключ AES-256-GCM: 32 случайных байта в виде 64 шестнадцатеричных символов. Значение генерируете вы, а не получаете от поставщика удостоверений.

   ```bash
   export OIDC_COOKIE_SECRET="$(openssl rand -hex 32)"
   ```

2. Сохраните сведения о клиенте интерфейса из IdP в переменных окружения. URI перенаправления должен соответствовать адресу интерфейса и быть зарегистрирован в IdP как допустимый. В следующем примере используется локальный адрес, чтобы сначала проверить процесс входа. При публикации интерфейса на имени хоста замените значение на это имя и зарегистрируйте его в IdP.

   ```sh
   export ISSUER_URL=https://keycloak.example.com/realms/agentgateway
   export UI_CLIENT_ID=agentgateway-ui
   export UI_CLIENT_SECRET=<client-secret>
   export REDIRECT_URI=http://localhost:4001/oauth/callback
   ```

3. Добавьте политику `oidc` в раздел `ui` файла конфигурации. Следующий пример перенаправляет неаутентифицированных пользователей на `ui-gateway` к поставщику OIDC для входа. Необязательная политика `authorization` дополнительно ограничивает доступ пользователями с адресом электронной почты, заканчивающимся на `@example.com`.

   Agentgateway подставляет переменные окружения при загрузке файла конфигурации, поэтому можно ссылаться на значения, экспортированные на предыдущем шаге, вместо записи секрета клиента в файл.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 4000
     ui-gateway:
       port: 4001
   ui:
     gateways: [ui-gateway]
     policies:
       oidc:
         issuer: ${ISSUER_URL}
         clientId: ${UI_CLIENT_ID}
         clientSecret: ${UI_CLIENT_SECRET}
         redirectURI: ${REDIRECT_URI}
         scopes:
         - profile
         - email
       authorization:
         rules:
         - allow: jwt.email.endsWith("@example.com")
   ```

   > [!TIP]
   > Полный список полей политики `oidc` и готовую к запуску конфигурацию Keycloak см. в разделе {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Браузерная аутентификация OIDC]({{< link-hextra path="/documentation/configuration/security/authentication/oidc" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Браузерная аутентификация OIDC]({{< link-hextra path="/documentation/configuration/security/oidc" >}}){{< /version >}} и в [примере `traffic-unified-gateway`](https://github.com/agentgateway/agentgateway/tree/main/examples/traffic-unified-gateway) репозитория agentgateway.

4. Запустите agentgateway с обновлённой конфигурацией.

   {{< tabs >}}
   {{% tab name="Бинарный файл" %}}
   ```sh
   agentgateway -f config.yaml
   ```
   {{% /tab %}}
   {{% tab name="Docker" %}}
   Передайте каждую переменную окружения контейнеру через `-e`. У контейнера собственное окружение, поэтому экспортированные в оболочке значения недоступны внутри него, пока вы их не передадите.

   ```sh
   docker run -d \
     --name agentgateway \
     --user "$(id -u):$(id -g)" \
     -v "$PWD/config.yaml:/config.yaml" \
     -p 4000:4000 -p 4001:4001 \
     -e OIDC_COOKIE_SECRET \
     -e ISSUER_URL \
     -e UI_CLIENT_ID \
     -e UI_CLIENT_SECRET \
     -e REDIRECT_URI \
     {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}} \
     -f /config.yaml
   ```

   > [!IMPORTANT]
   > Контейнер должен разрешать имя и иметь доступ к адресу `ISSUER_URL`, как и браузер: agentgateway перенаправляет браузер туда для входа. Издатель на `localhost` указывает на сам контейнер, а не на ваш хост. В обоих местах используйте маршрутизируемый адрес IdP.
   {{% /tab %}}
   {{< /tabs >}}

5. Откройте интерфейс по адресу шлюза, например [http://localhost:4001/ui/](http://localhost:4001/ui/). Вместо немедленной загрузки интерфейса agentgateway перенаправляет вас к поставщику OIDC для входа. После аутентификации вы возвращаетесь в интерфейс.
