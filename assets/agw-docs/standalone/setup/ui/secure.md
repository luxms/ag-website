## Обзор {#about}

Чтобы требовать аутентификацию пользователей, примените браузерную политику {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[OIDC]({{< link-hextra path="/documentation/configuration/security/authentication/oidc/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[OIDC]({{< link-hextra path="/documentation/configuration/security/oidc/" >}}){{< /version >}} к шлюзу, обслуживающему интерфейс. Неаутентифицированные запросы перенаправляются к поставщику удостоверений (IdP) для входа, а до интерфейса доходят только запросы, прошедшие политики из `ui.policies`.

Раздел `ui.policies` принимает те же политики, что и маршрут, поэтому для программного доступа можно также использовать аутентификацию {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}}, {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[базовую]({{< link-hextra path="/documentation/configuration/security/authentication/basic-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[базовую]({{< link-hextra path="/documentation/configuration/security/basic-authn/" >}}){{< /version >}} или {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[по ключу API]({{< link-hextra path="/documentation/configuration/security/authentication/apikey-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[по ключу API]({{< link-hextra path="/documentation/configuration/security/apikey-authn/" >}}){{< /version >}}. Чтобы ограничить круг допущенных аутентифицированных пользователей, добавьте {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[политику авторизации]({{< link-hextra path="/documentation/configuration/security/authorization/http-authz/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[политику авторизации]({{< link-hextra path="/documentation/configuration/security/http-authz/" >}}){{< /version >}} рядом с политикой аутентификации. Чтобы передать решение о доступе собственному сервису политик, например Open Policy Agent (OPA), используйте политику {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[внешней авторизации]({{< link-hextra path="/documentation/configuration/security/authorization/external-authz/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[внешней авторизации]({{< link-hextra path="/documentation/configuration/security/external-authz/" >}}){{< /version >}} (`extAuthz`). Раздел `ui.policies` также принимает политики [совместного использования ресурсов между источниками (CORS)]({{< link-hextra path="/documentation/configuration/security/cors/" >}}) и [защиты от подделки межсайтовых запросов (CSRF)]({{< link-hextra path="/documentation/configuration/security/csrf/" >}}).

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
Политика `oidc` в `ui.policies` также принимает ID-токены Bearer, поэтому клиенты CLI могут обращаться к API интерфейса без браузерной сессии. Клиент отправляет ID-токен от того же поставщика удостоверений и клиента в заголовке `Authorization: Bearer <token>`. По умолчанию используется `credentials: sessionOrBearer`. Чтобы принимать только браузерные сессии, задайте `credentials: session`. Подробнее см. {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Токены Bearer для клиентов API]({{< link-hextra path="/documentation/configuration/security/authentication/oidc/#bearer-id-tokens" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Токены Bearer для клиентов API]({{< link-hextra path="/documentation/configuration/security/oidc/#bearer-id-tokens" >}}){{< /version >}}.
{{< /version >}}
{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
Также принимаются токены доступа Bearer, если эмитент подписал токен, а его поле `aud` включает идентификатор клиента. Чтобы ограничить набор принимаемых токенов, добавьте правила авторизации с проверкой конкретных полей, например `jwt.azp`.
{{< /version >}}

> [!NOTE]
> Политика в `ui.policies` применяется только к шлюзам из раздела `ui`. Она не распространяется на копию веб-интерфейса через административный интерфейс, которая остаётся без аутентификации. По умолчанию это безопасно, поскольку административный адрес ограничен loopback, но это ещё одна причина не менять его. Подробнее см. [Веб-интерфейс и административный интерфейс — разные вещи]({{< link-hextra path="/documentation/setup/ui/#admin-interface" >}}).

## Перед началом работы {#before-you-begin}

1. [Установите автономный agentgateway]({{< link-hextra path="/documentation/setup/install/" >}}).
2. [Разместите интерфейс на отдельном шлюзе]({{< link-hextra path="/documentation/setup/ui/gateway-ui/" >}}). Примеры на этой странице применяют политику OIDC к `ui-gateway` на порту `4001`, созданному в том руководстве.
3. Настройте IdP, например Keycloak или Microsoft Entra ID. Рассмотрите создание отдельного клиента для интерфейса, например `agentgateway-ui`. Инструкции для отдельных поставщиков приведены в разделе [Интеграции с поставщиками удостоверений]({{< link-hextra path="/integrations/auth/" >}}).

## Бинарный файл и Docker {#secure-binary-docker}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Политики можно добавить через интерфейс или в файле конфигурации.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
Возможность сохранения из интерфейса зависит от режима хранения. Подробнее см. [Сохранение изменений из интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}). Политики доступа также требуют размещения интерфейса на шлюзе, например `ui-gateway` из руководства [Размещение интерфейса на отдельном шлюзе]({{< link-hextra path="/documentation/setup/ui/gateway-ui/" >}}).

1. Задайте переменные окружения для ключа cookie сессии и клиента интерфейса, созданного в IdP.
   * `OIDC_COOKIE_SECRET` — ключ AES-256-GCM, которым agentgateway шифрует cookie сессии. Сгенерируйте 32 случайных байта в виде 64 шестнадцатеричных символов. Без этого ключа agentgateway не запускается с политикой `oidc`.
   * `REDIRECT_URI` должен соответствовать адресу интерфейса и быть зарегистрирован в IdP как допустимый URI перенаправления.

   ```sh
   export OIDC_COOKIE_SECRET="$(openssl rand -hex 32)"
   export ISSUER_URL=https://keycloak.example.com/realms/agentgateway
   export UI_CLIENT_ID=agentgateway-ui
   export UI_CLIENT_SECRET=<client-secret>
   export REDIRECT_URI=http://localhost:4001/oauth/callback
   ```

2. Перезапустите agentgateway из той же оболочки, чтобы переменные присутствовали в его окружении. В режиме хранения `hybrid` agentgateway нужен только `OIDC_COOKIE_SECRET`: остальные значения вы введёте в интерфейсе как литералы позже. В Docker добавьте `-e OIDC_COOKIE_SECRET -e ISSUER_URL -e UI_CLIENT_ID -e UI_CLIENT_SECRET -e REDIRECT_URI` к команде `docker run`. Полная команда приведена на вкладке **Docker** внутри вкладки **Файл конфигурации**.
3. Откройте страницу **Settings** > **UI** через административный интерфейс, например [http://localhost:15000/ui/settings/ui](http://localhost:15000/ui/settings/ui). Политики не применяются к административному интерфейсу, поэтому во время редактирования вы сохраняете доступ. Убедитесь, что в списке **Public gateway** указан `ui-gateway`.
4. В разделе **UI access policies** нажмите карточку **OIDC** и настройте следующие поля. В режиме хранения `file` можно вводить ссылки на переменные окружения, которые agentgateway подставляет при загрузке конфигурации. Так секрет клиента не записывается в файл.

   В режиме хранения `hybrid` agentgateway сохраняет значения как введено и не подставляет переменные окружения, поэтому снимки экрана и следующие ссылки на переменные неприменимы. Введите буквальные значения; при этом секрет клиента также попадёт в базу данных. Чтобы не хранить секрет в базе, задайте политику OIDC в файле конфигурации, как показано на вкладке **Файл конфигурации**. Ссылка на переменную в поле **Issuer** приводит к ошибке сохранения, например `invalid discovery uri derived from issuer '${ISSUER_URL}'`. Подробнее см. [Режим `hybrid`]({{< link-hextra path="/documentation/setup/storage/#binary-hybrid" >}}).

   1. **Issuer**: `${ISSUER_URL}` или URL издателя в режиме `hybrid`
   2. **Client ID**: `${UI_CLIENT_ID}` или идентификатор клиента в режиме `hybrid`
   3. **Client secret**: `${UI_CLIENT_SECRET}` или секрет клиента в режиме `hybrid`
   4. **Redirect URI**: `${REDIRECT_URI}` или URI перенаправления в режиме `hybrid`
   5. **Additional scopes**: нажмите предложенные значения `profile` и `email`.

   {{< reuse-image src="img/ui-settings-oidc.png" srcDark="img/ui-settings-oidc-dark.png" alt="Панель настроек OIDC интерфейса с URL издателя из переменной окружения ISSUER_URL" >}}

   {{< reuse-image src="img/ui-settings-oidc-client.png" srcDark="img/ui-settings-oidc-client-dark.png" alt="Панель настроек OIDC интерфейса, прокрученная к переменным окружения идентификатора и секрета клиента, URI перенаправления и областям profile и email" >}}

5. Нажмите **Save policy**. Сохранение завершается ошибкой, если agentgateway не может получить документ обнаружения OIDC от издателя. В режиме хранения `file` сохранение также завершается ошибкой, если переменная окружения, на которую есть ссылка, не задана.
6. Необязательно: ограничьте доступ пользователями с адресом электронной почты, заканчивающимся на `@example.com`.
   1. Нажмите карточку **Authorization**, затем **Add rule**.
   2. Оставьте действие **Allow** и замените пример выражения на `jwt.email.endsWith("@example.com")`.
   3. Нажмите **Save policy**.
7. Откройте интерфейс по адресу шлюза, например [http://localhost:4001/ui/](http://localhost:4001/ui/). Вместо интерфейса agentgateway показывает страницу **Sign in**. Нажмите **Sign in with SSO**, чтобы войти через поставщика OIDC. После аутентификации вы вернётесь в интерфейс.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/setup/ui/secure-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/standalone/setup/ui/secure-config.md" >}}
{{% /version %}}

## Helm {#secure-helm}

1. Сохраните сведения о клиенте интерфейса из IdP в переменных окружения. URI перенаправления должен соответствовать адресу, на котором опубликован интерфейс, и быть зарегистрирован в IdP как допустимый. Если планируете [опубликовать интерфейс]({{< link-hextra path="/documentation/setup/ui/expose-ui/" >}}) на имени хоста, используйте его сразу, чтобы позднее не регистрировать второй URI перенаправления.

   ```sh
   export ISSUER_URL=https://keycloak.example.com/realms/agentgateway
   export UI_CLIENT_ID=agentgateway-ui
   export UI_CLIENT_SECRET=<client-secret>
   export REDIRECT_URI=https://agentgateway.example.com/oauth/callback
   ```

2. Создайте Secret с ключом шифрования cookie сессии и секретом клиента OIDC.

   После входа пользователя agentgateway хранит сессию в браузерном cookie, зашифрованном ключом шифрования cookie сессии. Ключ — случайное значение, которое генерируете вы, а не получаете от IdP. Agentgateway требует ключ AES-256-GCM: 32 случайных байта, представленных 64 шестнадцатеричными символами. При заданной политике `oidc` agentgateway отказывается запускаться, если ключ отсутствует или имеет другую длину.

   ```sh
   kubectl create secret generic agentgateway-ui-secrets \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --from-literal=OIDC_COOKIE_SECRET="$(openssl rand -hex 32)" \
     --from-literal=UI_CLIENT_SECRET="${UI_CLIENT_SECRET}"
   ```

   > [!NOTE]
   > Имя Secret выбираете вы и передаёте чарту через значение `oidc.cookieSecretName` на следующем шаге. Однако ключ внутри Secret должен называться `OIDC_COOKIE_SECRET`: чарт читает именно его. Ключ секрета клиента может иметь любое имя, если запись `extraEnv`, добавленная на следующем шаге, ссылается на то же имя. Здесь оба значения хранятся в одном Secret, но их можно разделить. Тогда задайте `oidc.cookieSecretName` равным имени Secret с ключом cookie, а запись `extraEnv` направьте на Secret с секретом клиента.

3. Добавьте политику OIDC в раздел `ui`, укажите чарту Secret и передайте секрет клиента в под через переменную окружения.

   {{< version exclude-if="1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
   Задайте значение чарта `oidc.enabled: true` для передачи `OIDC_COOKIE_SECRET` из указанного Secret. Одного `oidc.cookieSecretName` недостаточно для передачи ключа, а без него agentgateway не может запуститься с политикой OIDC.
   {{< /version >}}

   Heredoc на этом шаге не заключён в кавычки, поэтому оболочка подставляет издателя, идентификатор клиента и URI перенаправления при записи файла. Ссылка `\$UI_CLIENT_SECRET` экранирована и остаётся в файле как литерал `$UI_CLIENT_SECRET`, который agentgateway разрешает из окружения пода при запуске. Так секрет клиента остаётся в Secret и не попадает в ConfigMap.

   ```yaml
   cat <<EOF > values.yaml
   config:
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
           clientSecret: \$UI_CLIENT_SECRET
           redirectURI: ${REDIRECT_URI}
           scopes:
           - profile
           - email
     routes:
     - matches:
       - path:
           pathPrefix: /
       backends:
       - host: httpbin.httpbin.svc.cluster.local:8000
   oidc:{{< version exclude-if="1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
     enabled: true{{< /version >}}
     cookieSecretName: agentgateway-ui-secrets
   extraEnv:
   - name: UI_CLIENT_SECRET
     valueFrom:
       secretKeyRef:
         name: agentgateway-ui-secrets
         key: UI_CLIENT_SECRET
   EOF
   ```

4. Обновите релиз с вашим файлом значений.

   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

5. Убедитесь, что под работает.

   ```sh
   kubectl get pods -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     -l app.kubernetes.io/name={{< reuse "agw-docs/standalone/helm-standalone-chart-name.md" >}}
   ```

6. Снова настройте перенаправление порта интерфейса и убедитесь, что неаутентифицированный запрос перенаправляется к IdP.

   ```sh
   kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 4001:4001
   ```

   ```sh
   curl -s -o /dev/null -D- http://localhost:4001/ui | grep -i location
   ```

   Пример вывода:

   ```txt
   location: https://keycloak.example.com/realms/agentgateway/protocol/openid-connect/auth?response_type=code&client_id=agentgateway-ui&...
   ```

> [!IMPORTANT]
> Agentgateway получает документ обнаружения OIDC при запуске, поэтому издатель должен быть доступен из пода. Если получить документ не удаётся, под не запускается, а журналы сообщают `failed to decode oidc discovery response from uri`. Если после добавления политики под переходит в `CrashLoopBackOff`, проверьте URL издателя и ограничения исходящего трафика.

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}
## Выбор прав пользователей {#access-model}

Политики в `ui.policies` определяют действия, доступные пользователям после входа, что позволяет согласовать доступ к интерфейсу с командами в IdP. Каждый запрос к странице интерфейса или его API проходит через политики. По умолчанию вошедший пользователь получает полный доступ, что подходит небольшой команде администраторов. Он включает сохранение изменений конфигурации, управление всеми виртуальными ключами и редактирование `ui.policies`.

Чтобы предоставить пользователям разные права, выберите один из следующих вариантов.

| Вариант | Результат |
| -- | -- |
| Правила авторизации | Определяют ваши роли по утверждениям IdP, методу и пути запроса. Например, одна группа может сохранять изменения, а все остальные — только просматривать. Подробнее см. [Настройка группы администраторов](#admin-group). |
| Политика `extAuthz` | Ваш сервис авторизации, например OPA, принимает решение для каждого запроса интерфейса по любым заданным вами правилам для пользователей. Подробнее см. {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Внешняя авторизация]({{< link-hextra path="/documentation/configuration/security/authorization/external-authz/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Внешняя авторизация]({{< link-hextra path="/documentation/configuration/security/external-authz/" >}}){{< /version >}}. |
| Режим хранения `readOnly` | Все пользователи могут просматривать интерфейс, а все изменения конфигурации вносятся через файл конфигурации. Подробнее см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/#binary-readonly" >}}). |

### Настройка группы администраторов {#admin-group}

Добавьте правила `allow` в политику `authorization` раздела `ui.policies`, чтобы одна группа пользователей могла сохранять изменения, а остальные — только просматривать. Следующий пример предоставляет полный доступ участникам группы `agentgateway-admins`. Перед добавлением правил убедитесь, что IdP добавляет утверждение `groups` в ID-токен. Без него правило группы не совпадает, и сохранение через интерфейс на шлюзе возвращает `403`. Имена утверждения и групп зависят от конфигурации IdP.

В примере используются следующие правила.

| Правило | Результат |
| -- | -- |
| `"agentgateway-admins" in jwt.groups` | Участники группы имеют полный доступ, включая сохранение изменений. |
| `request.method == "GET"` | Все остальные пользователи могут открывать страницы интерфейса и читать конфигурацию, включая секреты, записанные непосредственно в файле: виртуальные ключи, ключи API поставщиков и секреты клиентов OIDC. Чтобы скрыть секреты, ограничьте это правило нужными пользователям путями или используйте политику `extAuthz`. |
| `request.path.startsWith("/api/logs/") \|\| request.path == "/api/cel"` | Все остальные пользователи также могут искать и просматривать поток журналов запросов, смотреть аналитику и использовать площадку Common Expression Language (CEL). Эти страницы запрашивают данные через `POST`, поэтому правило включает их в права просмотра. |

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< tabs >}}
{{% tab name="Интерфейс" %}}
1. При установке через Helm настройте перенаправление административного порта.

   ```sh
   kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 15000:15000
   ```

2. Откройте страницу **Settings** > **UI** через административный интерфейс, например [http://localhost:15000/ui/settings/ui](http://localhost:15000/ui/settings/ui).
3. В разделе **UI access policies** нажмите карточку **Authorization**.
4. Для каждого правила из таблицы нажмите **Add rule**, оставьте действие **Allow** и введите выражение.
5. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/setup/ui/secure-admin-group-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.6.x" %}}
{{< reuse "agw-docs/standalone/setup/ui/secure-admin-group-config.md" >}}
{{% /version %}}

#### Проверка правил {#verify-the-rules}

1. Войдите в интерфейс на шлюзе как участник группы `agentgateway-admins` и сохраните изменение, чтобы проверить срабатывание правила группы. Если сохранение возвращает `403`, проверьте имя и значения утверждения `groups` в IdP и обновите правило.
2. Войдите как пользователь вне группы и убедитесь, что можете просматривать интерфейс. При сохранении изменения шлюз возвращает `403`: сохранять изменения, включая изменения `ui.policies`, могут только участники группы.

## Выбор способа идентификации пользователей {#signed-in-user}

Agentgateway идентифицирует пользователя каждого запроса атрибутом `agentgateway.user`. Это значение записывается в журналы запросов, аналитику и сведения о [владельцах виртуальных ключей]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/#key-owners" >}}). По умолчанию берётся значение из первого непустого источника в следующем порядке:

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}
1. Поле `email`, затем поле `sub` токена JWT или сеанса OIDC.
2. Метаданные виртуального ключа в следующем порядке: `agentgateway.dev/owner`, `user`, `owner`.
3. Имя пользователя из запроса с базовой аутентификацией
4. Удостоверение клиента из соединения с взаимной TLS-аутентификацией (mTLS), например удостоверение рабочей нагрузки или общее имя сертификата клиента
{{< /version >}}
{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}
1. Метаданные виртуального ключа в порядке: `agentgateway.dev/owner`, `user`, `name`, затем `owner`
2. Утверждение `sub`, затем `email` из JWT или сессии OIDC
3. Имя пользователя из запроса с базовой аутентификацией
4. Удостоверение клиента из соединения с взаимной TLS-аутентификацией (mTLS), например удостоверение рабочей нагрузки или общее имя сертификата клиента
{{< /version >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}
Выберите значение, по которому будут определяться пользователи. По умолчанию записывается поле `email`, удобное для чтения в журналах и аналитике. Многие провайдеры удостоверений записывают в `sub` постоянный идентификатор, например UUID `1ed4bac1-9a81-4867-a81f-04cfc58bf0b2` в Keycloak. Чтобы записывать этот идентификатор, задайте для атрибута пользователя следующее выражение CEL.

Выражение полностью переопределяет порядок проверки, включая источники помимо JWT. Например, если задать только `jwt.sub`, для запросов с виртуальным ключом пользователь больше не записывается. Владельцы ключей исчезнут из журналов запросов. Следующее выражение сохраняет порядок по умолчанию и проверяет поле `sub` перед `email`.

```txt
coalesce(jwt.sub, jwt.email, apiKey["agentgateway.dev/owner"], apiKey.user, apiKey.owner, basicAuth.username, source.identity.namespace + "/" + source.identity.serviceAccount, source.subjectCn, null)
```

> [!NOTE]
> Чтобы сохранить порядок из предыдущих выпусков, задайте для атрибута пользователя следующее выражение. Оно проверяет метаданные виртуального ключа, включая поле `name`, перед JWT и проверяет поле `sub` перед `email`. У ключей, уже созданных пользователями в веб-интерфейсе, сохраняется владелец на основе `sub`. История запросов пользователя делится на записи до перехода с `sub` на `email` и после него.
>
> ```txt
> coalesce(apiKey["agentgateway.dev/owner"], apiKey.user, apiKey.name, apiKey.owner, jwt.sub, jwt.email, basicAuth.username, source.identity.namespace + "/" + source.identity.serviceAccount, source.subjectCn, null)
> ```
{{< /version >}}
{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}
Вы выбираете, какое значение идентифицирует пользователей. Многие IdP задают утверждению `sub` стабильный идентификатор, например UUID `1ed4bac1-9a81-4867-a81f-04cfc58bf0b2` в Keycloak. Чтобы вместо него записывать адреса электронной почты, задайте атрибуту пользователя следующее выражение CEL.

Выражение заменяет весь порядок по умолчанию, а не только часть JWT. Например, если задать атрибут только как `jwt.email`, запросы с виртуальным ключом перестанут записывать пользователя и владельцы ключей исчезнут из журналов запросов. Следующее выражение сохраняет порядок по умолчанию и проверяет утверждение `email` перед `sub`.

```txt
coalesce(apiKey["agentgateway.dev/owner"], apiKey.user, apiKey.name, apiKey.owner, jwt.email, jwt.sub, basicAuth.username, source.identity.namespace + "/" + source.identity.serviceAccount, source.subjectCn, null)
```
{{< /version >}}

{{< tabs >}}
{{% tab name="Интерфейс" %}}
1. Откройте страницу **Logs** и нажмите **Settings**.
2. В разделе **Request log identity** панели **Log settings** введите выражение в поле **User attribute**.
3. Нажмите **Save settings**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Задайте выражение в поле `standardAttributes.user` раздела `config` файла конфигурации. При установке через Helm это поле `config.config.standardAttributes.user` файла значений, поскольку значение `config` содержит весь файл конфигурации.

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}
```yaml
config:
  standardAttributes:
    user: 'coalesce(jwt.sub, jwt.email, apiKey["agentgateway.dev/owner"], apiKey.user, apiKey.owner, basicAuth.username, source.identity.namespace + "/" + source.identity.serviceAccount, source.subjectCn, null)'
```
{{< /version >}}
{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}
```yaml
config:
  standardAttributes:
    user: 'coalesce(apiKey["agentgateway.dev/owner"], apiKey.user, apiKey.name, apiKey.owner, jwt.email, jwt.sub, basicAuth.username, source.identity.namespace + "/" + source.identity.serviceAccount, source.subjectCn, null)'
```
{{< /version >}}
{{% /tab %}}
{{< /tabs >}}

Можно использовать любое выражение CEL, возвращающее строку. Меню учётной записи показывает имя и адрес электронной почты из утверждений `name` (или `preferred_username`) и `email`, поэтому выражение меняет меню только при отсутствии обоих значений в токене. Для сессии OIDC, если выражение не возвращает значение, agentgateway использует утверждение `sub`, чтобы меню учётной записи и **Sign out** оставались доступны.

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}
Пользователь, группа и сеанс также записываются в stdout и журналы доступа OTLP, а также в интервалы трассировки под именами `agentgateway.user`, `agentgateway.group` и `agentgateway.session`. Чтобы исключить их из журналов, которые передаются во внешние системы, см. раздел [Исключение идентификаторов пользователей из экспортируемых журналов]({{< link-hextra path="/documentation/observability/access-logs/view/#identity-in-logs" >}}).
{{< /version >}}


#### Проверка изменений {#verify-the-changes}
Откройте конечную точку `/api/runtime` в браузере, в котором вы вошли в интерфейс, например [http://localhost:4001/api/runtime](http://localhost:4001/api/runtime). Поле `subject` объекта `user` показывает значение, записываемое agentgateway для ваших запросов.

```json
"user": {
  "subject": "alice@example.com",
  "name": "Alice Admin",
  "email": "alice@example.com",
  "canLogout": true
}
```

{{< /version >}}

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
## Аутентификация доступа из CLI {#agctl}

Чтобы обращаться к API ресурсов интерфейса из командной строки, настройте [профиль подключения agctl]({{< link-hextra path="/documentation/operations/config-resources/#save-connection-profiles" >}}) с плагином учётных данных exec. Политика аутентификации API должна принимать учётные данные, возвращаемые плагином, например токен JWT Bearer. Браузерная сессия OIDC не аутентифицирует запросы CLI.

Для проверки подключения выполните `agctl standalone --gateway <profile-name> get all`. Задайте URL профиля равным адресу шлюза с аутентификацией, без `/ui` и `/api`. Административный адрес остаётся отдельным способом доступа без аутентификации, как описано выше.
{{< /version >}}

## Следующие шаги {#next-steps}

* [Опубликуйте интерфейс]({{< link-hextra path="/documentation/setup/ui/expose-ui/" >}}) на собственном имени хоста с HTTPS теперь, когда требуется вход.
* [Выберите место хранения конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}), чтобы интерфейс мог сохранять изменения.
{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}
* [Узнайте владельца каждого виртуального ключа]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/#key-owners" >}}) и его влияние на журналы запросов.
{{< /version >}}
