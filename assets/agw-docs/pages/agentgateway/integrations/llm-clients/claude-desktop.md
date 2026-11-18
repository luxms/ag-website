Настройте [Claude Desktop](https://claude.com/download) для маршрутизации запросов через прокси agentgateway.

## О режиме стороннего инференса {#about}

{{< reuse "agw-docs/snippets/claude-desktop-3p.md" >}}

В этом руководстве agentgateway запускается на той же машине, что и Claude Desktop, с адресом loopback `127.0.0.1`, поэтому сертификат не нужен. Для обращения Claude Desktop к прокси agentgateway на другом хосте предоставьте прокси через HTTPS. Подробнее см. [Слушатели HTTPS]({{< link-hextra path="/documentation/configuration/listeners/#https-listeners" >}}).

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Установите [Claude Desktop](https://claude.com/download).
3. Выберите способ аутентификации вызывающих клиентов на прокси.

   | Метод | Когда использовать | Оплата вышестоящего сервиса |
   | -- | -- | -- |
   | **[Ключ API шлюза](#gateway-api-key)** | Рекомендуемая отправная точка. Agentgateway проверяет клиентский ключ и добавляет отдельно управляемый ключ API Anthropic при обращении к провайдеру. | Учётная запись Anthropic API |
   | **[Провайдер удостоверений](#sso)** | Рекомендуется для корпоративного развёртывания. Agentgateway проверяет токен OIDC каждого пользователя и добавляет отдельно управляемый ключ API Anthropic при обращении к провайдеру. | Учётная запись Anthropic API |
   | **[Сквозная передача подписки Claude](#configure-agentgateway)** | Расширенный вариант для сохранения использования подписки Claude каждого пользователя. Agentgateway передаёт токен пользователя провайдеру и не аутентифицирует вызывающего клиента самостоятельно. | Подписка Claude пользователя |

   Для ключа API шлюза настройте в agentgateway модель LLM и [виртуальный ключ API]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}). Для сквозной передачи подписки нужна подписка Claude Pro, Max, Team или Enterprise и [Claude Code CLI](https://code.claude.com/docs), предоставляющий команду `claude setup-token`. Для аутентификации через провайдера удостоверений нужны провайдер OIDC и ключ API Anthropic, который прокси отправляет провайдеру.







## Использование Client Setup с ключом API шлюза {#gateway-api-key}

{{< reuse "agw-docs/snippets/llm-client-setup-callout.md" >}}

Для Claude Desktop Client Setup выдаёт URL шлюза и ключ API, но не задаёт имя модели в Claude Desktop. Маршрут шлюза уже должен принимать ключ и поддерживать API Anthropic Messages по `/v1/messages`, а agentgateway должен хранить учётные данные вышестоящего провайдера. Конечной точки, предоставляющей только OpenAI-совместимый API `/v1/chat/completions`, недостаточно. Подробнее о веб-интерфейсе см. [Веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/" >}}).

Для управляемого развёртывания см. [Управление ключами API шлюза с помощью Microsoft Intune]({{< link-hextra
path="/integrations/llm/clients/microsoft-intune/#claude-gateway-api-key" >}}).



Чтобы сохранить оплату по подписке каждого пользователя вместо использования ключа API шлюза, перейдите к следующей расширенной конфигурации.


## Необязательно: сквозная передача подписки Claude {#configure-agentgateway}

Запустите agentgateway с конфигурацией Teams. Agentgateway слушает порт `4001` и направляет запросы в Anthropic.

1. Создайте файл конфигурации.

   ```yaml
   cat > config.yaml << 'EOF'
   gateways:
     default:
       port: 4001
       protocol: HTTP
   llm:
     models:
     - name: '*'
       provider: anthropic
   EOF
   ```

2. Запустите agentgateway.

   ```bash
   agentgateway -f config.yaml
   ```

У модели намеренно нет `apiKey`. В режиме подписки токен Bearer, который каждый пользователь создаёт через `claude setup-token`, должен проходить через agentgateway в Anthropic. Не добавляйте ключ API провайдера и не применяйте к этой модели политику виртуальных ключей API.




{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}
Используйте `*` для передачи запрошенного Claude Desktop идентификатора модели в Anthropic, если шлюз обслуживает только Anthropic.

{{< reuse "agw-docs/snippets/model-exposure-patterns-tip.md" >}}
{{< /version >}}

> [!NOTE]
> Claude Code автоматически отправляет заголовок `anthropic-beta: oauth-2025-04-20`, необходимый для аутентификации на основе OAuth. Для Claude Desktop этот заголовок тоже может потребоваться в зависимости от версии клиента. Если запросы завершаются ошибкой 400, добавьте заголовок к модели в конфигурации:
>
> ```yaml
> llm:
>   models:
>   - name: '*'
>     provider: anthropic
>     requestHeaders:
>       add:
>         anthropic-beta: oauth-2025-04-20
> ```

## Настройка Claude Desktop с подпиской Claude {#configure-claude-desktop}

1. Получите токен Bearer для своей учётной записи Claude.

   ```bash
   claude setup-token
   ```

   Скопируйте токен, выведенный в терминал.

2. Откройте Claude Desktop и включите режим разработчика: **Help → Troubleshooting → Enable Developer Mode**. Затем полностью закройте и снова запустите Claude Desktop. В строке меню появится новое меню **Developer**.

3. В строке меню перейдите в **Developer → Configure Third Party Inference → Gateway**.

4. Введите URL шлюза. Используйте `127.0.0.1`, а не `localhost`.

   ```
   http://127.0.0.1:4001
   ```

5. В **Credential kind** выберите **Static API key**. В **Gateway auth scheme** выберите **Bearer** и введите токен из шага 1 в **Gateway API key**. Каждый пользователь должен использовать собственный токен подписки. Для аутентификации через провайдера удостоверений и использования централизованно управляемых учётных данных провайдера см. [Аутентификация пользователей через провайдера удостоверений](#sso).






6. Откройте **Models** и добавьте хотя бы один полный идентификатор модели, доступной по подписке, например `claude-opus-5`. Не используйте псевдоним вроде `opus`. Первая запись — модель по умолчанию. Отключите **Model discovery** или оставьте его незаданным: при явном списке моделей обнаружение не нужно.




7. Нажмите **Test connection**. Claude Desktop проверяет инференс с первой настроенной моделью. Если модель явно не задана, тест сначала вызывает `<base-url>/v1/models`.


   {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}Agentgateway возвращает имена моделей из конфигурации, например `*`.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}Agentgateway возвращает идентификаторы моделей из конфигурации и каталога. Модель `*` для Anthropic перечисляет все модели Anthropic в каталоге.{{< /version >}}
   Список не отражает доступность моделей по вашей подписке. Явно задайте модель для теста.


   > [!NOTE]
   > При сквозной передаче подписки проверка соединения может вернуть HTTP 429 с `rate_limit_error`, даже если обычный инференс Cowork работает. Примените конфигурацию, отправьте безвредный промпт и проверьте журнал запросов agentgateway. Если фактический запрос `/v1/messages` возвращает HTTP 200, считайте результат проверки соединения ложноотрицательным.





8. Нажмите **Apply Changes**, затем полностью закройте Claude Desktop и откройте снова. Claude Desktop читает конфигурацию только при запуске.

   > [!NOTE]
   > В macOS Claude Desktop может не перейти в режим стороннего инференса только через панель настроек. Если после повторного открытия приложение всё ещё входит в Anthropic, задайте `deploymentMode` равным `3p` в файле сторонней конфигурации, затем снова закройте и откройте приложение.
   >
   > ```bash
   > python3 - <<'EOF'
   > import json, os
   > p = os.path.expanduser('~/Library/Application Support/Claude-3p/claude_desktop_config.json')
   > d = json.load(open(p))
   > d['deploymentMode'] = '3p'
   > open(p, 'w').write(json.dumps(d, indent=2))
   > EOF
   > ```

Для управляемого развёртывания этой конфигурации подписки см. [Управление подписками Claude с помощью Microsoft Intune]({{< link-hextra
path="/integrations/llm/clients/microsoft-intune/#claude-subscription" >}}).



## Аутентификация пользователей через провайдера удостоверений {#sso}

{{< reuse "agw-docs/snippets/claude-desktop-sso-overview.md" >}}

В следующих шагах в качестве примера провайдера удостоверений используется Microsoft Entra ID. Любой провайдер OpenID Connect (OIDC) работает так же. Подставьте собственные URL issuer, идентификатор клиента и URL JWKS.

1. Зарегистрируйте публичное клиентское приложение у провайдера удостоверений и запишите идентификатор клиента и URL issuer. Не создавайте секрет клиента. Следующие значения настраивают браузерный поток Claude Desktop.



   | Настройка | Значение |
   | -- | -- |
   | Тип клиента | Публичный клиент. Claude Desktop не хранит секрет клиента. |
   | URI перенаправления | `http://127.0.0.1/callback` |
   | Области доступа | `openid profile email offline_access` |

   > [!IMPORTANT]
   > Большинство сбоев связано с двумя особенностями URI перенаправления:
   >
   > * Включите путь `/callback`. Claude Desktop перенаправляет на `http://127.0.0.1:<port>/callback`, и регистрация только `http://127.0.0.1` не совпадёт. В Entra ID несоответствие возвращает `AADSTS50011`.
   > * Зарегистрируйте URI для нативного или настольного клиента, а не веб-клиента. Claude Desktop выбирает временный порт при каждом входе. Регистрация нативного клиента принимает любой порт loopback, как описано в [RFC 8252](https://datatracker.ietf.org/doc/html/rfc8252#section-7.3), а регистрация веб-клиента требует точного совпадения порта. В Entra ID выберите платформу **Mobile and desktop applications**. Браузерный и брокерный потоки authorization code не требуют устаревшего переключателя **Allow public client flows**; оставьте его выключенным.
   > * Не регистрируйте имя хоста agentgateway как URI перенаправления. Claude Desktop получает ответ авторизации, а затем отправляет полученный токен на URL шлюза в запросах инференса.



2. Сохраните идентификаторы регистрации и ключ API Anthropic, чтобы agentgateway мог их получить. При запуске agentgateway читает ссылки на переменные в файле конфигурации из среды.

   ```bash
   export TENANT_ID=<your-tenant-id>
   export CLIENT_ID=<your-client-id>
   export ANTHROPIC_API_KEY=<your-anthropic-api-key>
   ```

3. Обновите файл конфигурации для проверки токена и отправки ключа API Anthropic провайдеру. Интерактивный вход помещает токен провайдера удостоверений в заголовок `Authorization`, поэтому прокси должен сам предоставить учётные данные провайдера, а не передавать пользовательский токен дальше. Замените существующую аутентификацию по клиентскому ключу API, а не требуйте оба метода.

   ```yaml
   cat > config.yaml << 'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 4001
       protocol: HTTP
   llm:
     policies:
       jwtAuth:
         mode: strict
         issuer: https://login.microsoftonline.com/$TENANT_ID/v2.0
         audiences:
         - $CLIENT_ID
         jwks:
           url: https://login.microsoftonline.com/$TENANT_ID/discovery/v2.0/keys
     models:
     - name: '*'
       provider: anthropic
       params:
         apiKey: "$ANTHROPIC_API_KEY"
   EOF
   ```

   {{% reuse "agw-docs/snippets/review-table.md" %}}

   | Настройка | Описание |
   | -- | -- |
   | `jwtAuth.mode` | Задайте `strict`, чтобы agentgateway отклонял любой запрос без действительного токена. Значение по умолчанию `optional` допускает запросы вообще без токена. |
   | `jwtAuth.issuer` | Ожидаемое утверждение `iss`. Проверка issuer вместе с подписью связывает токен с вашим тенантом. |
   | `jwtAuth.audiences` | Ожидаемое утверждение `aud`. Для ID-токена аудитория — идентификатор зарегистрированного приложения. |
   | `jwtAuth.jwks.url` | Конечная точка JWKS, из которой agentgateway получает ключи подписи. |
   | `params.apiKey` | Ключ API Anthropic, который agentgateway отправляет провайдеру. Поскольку пользовательский токен аутентифицирует вызывающего клиента, эти учётные данные больше не поступают от клиента. |

   Используйте базовый URL issuer из примера. Не используйте в качестве issuer URL документа обнаружения OpenID, оканчивающийся на `/.well-known/openid-configuration`.



   Подробнее о проверке JWT см. {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Аутентификация JWT]({{< link-hextra path="/documentation/configuration/security/authentication/jwt-authn/" >}}){{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x,2026.7.1,2.3.x" >}}[Аутентификация JWT]({{< link-hextra path="/documentation/configuration/security/jwt-authn/" >}}){{< /version >}}.

4. Перезапустите agentgateway для загрузки новой конфигурации.

   ```bash
   agentgateway -f config.yaml
   ```

5. В Claude Desktop перейдите в **Developer → Configure Third Party Inference → Gateway** и задайте следующие поля.

   | Поле | Значение |
   | -- | -- |
   | Credential kind | **Interactive sign-in** |
   | Gateway base URL | `http://127.0.0.1:4001` |
   | Client ID | Идентификатор зарегистрированного приложения |
   | Issuer URL | `https://login.microsoftonline.com/$TENANT_ID/v2.0` |
   | Bearer token | **ID token** |
   | Scopes | `openid profile email offline_access` |
   | Sign-in flow | **Browser** для начальной проверки; используйте [руководство Intune]({{< link-hextra path="/integrations/llm/clients/microsoft-intune/#claude-entra" >}}) для перевода управляемых устройств на **Broker** |
   | Model discovery | **Off**, если используется фиксированный список моделей |
   | Models | Один или несколько полных идентификаторов моделей, предоставляемых бэкендом |

   {{< reuse "agw-docs/snippets/claude-desktop-id-token-warning.md" >}}

6. В Claude Desktop нажмите **Test connection**. Затем нажмите **Apply Changes**, полностью закройте Claude Desktop и откройте снова. Откроется окно браузера с провайдером удостоверений. После входа отправьте настоящий промпт и подтвердите успешный запрос `POST /v1/messages` в журналах agentgateway. Запрос должен вернуть HTTP 200 и включать `jwt.sub` вошедшего пользователя. Это подтверждает, что Claude Desktop отправил ID-токен Entra, а agentgateway проверил его перед пересылкой запроса.







## Отправка пользовательских заголовков {#headers}

Используйте поле **Custom inference headers**, чтобы добавлять заголовок к каждому запросу инференса, например идентификатор тенанта для сопоставления маршрутом или политикой. Claude Desktop отправляет эти заголовки одинаково в запросах Chat, Cowork и Code.

Чтобы передавать значение заголовка, меняющееся со временем, настройте помощник учётных данных. Это исполняемый файл, который Claude Desktop запускает без аргументов и который выводит либо токен без обёртки, либо объект JSON вида `{"token": "...", "headers": {"Name": "Value"}}`. Claude Desktop кэширует результат и повторно запускает помощник после истечения кэша без запроса пользователю и без перезапуска приложения. Заголовки помощника переопределяют одноимённые пользовательские заголовки инференса, а настроенный помощник заменяет любой статический ключ API. Используйте помощник для чтения краткоживущих учётных данных из хранилища секретов.

## Развёртывание в организации {#mdm}

Сначала настройте и проверьте одну машину в режиме разработчика. Когда подключение заработает, нажмите **Export** на панели **Configure Third Party Inference**, чтобы получить профиль для системы управления устройствами, и распространите его уже используемым инструментом, например Jamf, Intune, Workspace ONE или Group Policy. Пользователи получат конфигурацию при первом запуске и не будут ничего настраивать вручную.

Полное развёртывание через Microsoft Intune с Entra ID и принудительным использованием управляемых устройств описано в разделе [Управление Claude Desktop с помощью Microsoft Intune]({{< link-hextra
path="/integrations/llm/clients/microsoft-intune/#claude-entra" >}}).



Управляемая конфигурация имеет приоритет над локальными настройками, поэтому пользователь не может направить приложение на другую конечную точку. Способ доставки зависит от операционной системы.

| Операционная система | Управляемая конфигурация |
| -- | -- |
| macOS | Профиль конфигурации, записывающий `/Library/Managed Preferences/<user>/com.anthropic.claudefordesktop.plist` |
| Windows | Значения реестра в `HKLM\SOFTWARE\Policies\Claude`, переопределяющие любые значения в `HKCU` |
| Linux | Файл `/etc/claude-desktop/managed-settings.json`, принадлежащий root и недоступный для записи группе или остальным |

Следующий пример показывает форму для Linux. В macOS и Windows записывайте каждое значение как строку, включая числа, логические значения и вложенный JSON.

```json
{
  "inferenceProvider": "gateway",
  "inferenceGatewayBaseUrl": "https://agentgateway.example.com",
  "inferenceCredentialKind": "interactive",
  "inferenceGatewayOidcAuthFlow": "browser",
  "inferenceGatewayOidc": {
    "issuer": "https://login.microsoftonline.com/$TENANT_ID/v2.0",
    "clientId": "$CLIENT_ID",
    "scopes": "openid profile email offline_access",
    "bearerTokenType": "id_token"
  },
  "modelDiscoveryEnabled": false,
  "inferenceModels": ["claude-opus-5"],
  "inferenceCustomHeaders": {
    "X-Tenant-Id": "acme"
  }
}
```

Все доступные ключи и региональные профили для многорегионального развёртывания см. в [справочнике конфигурации Claude Desktop](https://claude.com/docs/third-party/claude-desktop/configuration).

## Проверка подключения {#verify-the-connection}

Отправьте сообщение в Claude Desktop. При успешном подключении ответы проходят через прокси agentgateway и отображаются в терминале, где он уже работает.

Ищите в выводе работающего agentgateway записи, подобные следующим:

```
info  request gateway=default/default listener=default route=internal/llm:request endpoint=api.anthropic.com:443 http.method=POST http.path=/v1/messages http.status=200 protocol=llm
```

Если настроена аутентификация по ключу API шлюза или OIDC в строгом режиме, отправьте запрос без заголовка `Authorization` и убедитесь, что agentgateway отклоняет его. Эта отрицательная проверка подтверждает, что маршрут не пропускает неаутентифицированные запросы.

## Устранение неполадок подключения {#troubleshoot-the-connection}

| Признак | Вероятная причина и действие |
| -- | -- |
| Проверка соединения вызывает неожиданный путь, например `/v1/v1/models` | Задайте базовый URL равным адресу шлюза без пути. Claude Desktop добавляет `/v1/models` и `/v1/messages`. |
| Подключение с ключом API шлюза возвращает HTTP 401 | Убедитесь, что Claude Desktop отправляет клиентский ключ, сгенерированный Client Setup, а маршрут защищён соответствующей политикой виртуальных ключей. |
| Вход Entra завершается HTTP `401`, а журналы agentgateway показывают `api key authentication failure` | Маршрут Claude Desktop всё ещё требует старый виртуальный ключ API. Замените эту аутентификацию проверкой JWT; не требуйте оба метода. |
| Entra Test connection проходит успешно, но после перезапуска в журнале появляется `InvalidToken` | Старый управляемый профиль восстановил статический ключ. Обновите назначенный профиль до `interactive`, удалите `inferenceGatewayApiKey`, синхронизируйте устройство и полностью перезапустите Claude Desktop. |
| Запрос с подпиской записывает `api key authentication failure` | Маршрут подписки защищён политикой виртуальных ключей API. Удалите её с этого маршрута, чтобы токен Bearer подписки мог пройти к провайдеру. |
| Тесту нужна хотя бы одна модель или обнаружение моделей {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}возвращает только `*`{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}перечисляет модели, недоступные по подписке{{< /version >}} | Добавьте полный идентификатор модели в **Models** и отключите или пропустите обнаружение моделей. |
| Anthropic возвращает `authentication_error` в режиме ключа API шлюза или OIDC | Убедитесь, что бэкенд хранит действительный ключ API Anthropic. |
| Anthropic возвращает `authentication_error` в режиме подписки | Сгенерируйте новый токен через `claude setup-token`, проверьте схему аутентификации **Bearer** и убедитесь, что бэкенд не добавляет ключ API провайдера. |
| Anthropic возвращает HTTP 400 в режиме подписки | Добавьте или перешлите `anthropic-beta: oauth-2025-04-20`, как описано в разделе [Настройка agentgateway с подпиской Claude](#configure-agentgateway). |
| Проверка соединения с подпиской возвращает HTTP 429, но обычный промпт успешен | Проверка соединения может дать ложноотрицательный результат при сквозной передаче подписки. Убедитесь в журнале agentgateway, что настоящий запрос `/v1/messages` возвращает HTTP 200, и используйте фактический инференс для окончательной проверки. |
| Обычный инференс возвращает HTTP 429 с `rate_limit_error` | Запрос достиг Anthropic, но подписка или учётная запись API могла достичь лимита использования либо временно ограничена. Проверьте соответствующую панель использования Anthropic или индикатор использования Claude, дождитесь сброса лимита либо выберите доступную модель. См. [справочник ошибок Claude](https://code.claude.com/docs/en/errors#usage-limits). |
| В выводе agentgateway нет запроса | Проверьте базовый URL, процесс agentgateway, сертификат удалённого хоста, DNS и сетевой путь. |

## Следующие шаги {#next-steps}

{{< cards >}}
  {{< card path="/integrations/llm/providers/anthropic" title="Провайдер Anthropic" subtitle="Полная конфигурация провайдера Anthropic" >}}
  {{< card path="/documentation/llm/prompt-guards/" title="Защитные проверки промптов" subtitle="Настройте защитные проверки запросов и ответов LLM" >}}
{{< /cards >}}
