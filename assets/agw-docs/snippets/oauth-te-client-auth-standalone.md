Поле `clientAuth` определяет, как agentgateway идентифицирует себя на конечной точке токенов. Задайте одно из трёх значений `method`. Если полностью опустить `clientAuth`, agentgateway не отправляет поля аутентификации клиента: это подходит для публичного клиента или конечной точки, использующей другой способ аутентификации.

{{< tabs >}}
{{% tab name="clientSecretBasic" %}}
Отправляйте идентификатор и секрет клиента в заголовке HTTP Basic `Authorization` ([RFC 6749 §2.3.1](https://datatracker.ietf.org/doc/html/rfc6749#section-2.3.1)). Это метод по умолчанию, ожидаемый большинством серверов авторизации.

```yaml
clientAuth:
  method: clientSecretBasic
  clientId: $CLIENT_ID
  clientSecret: $CLIENT_SECRET
```
{{% /tab %}}
{{% tab name="clientSecretPost" %}}
Отправляйте идентификатор и секрет клиента в теле формы запроса. Некоторые серверы, например поток on-behalf-of Microsoft Entra, принимают только этот метод.

```yaml
clientAuth:
  method: clientSecretPost
  clientId: $CLIENT_ID
  clientSecret: $CLIENT_SECRET
```
{{% /tab %}}
{{% tab name="privateKeyJwt" %}}
Отправляйте подписанное утверждение клиента вместо общего секрета ([RFC 7523](https://datatracker.ietf.org/doc/html/rfc7523)). Agentgateway подписывает краткосрочный JWT вашим закрытым ключом при каждом запросе токена, поэтому общий секрет не хранится в конфигурации и не передаётся серверу авторизации.

```yaml
clientAuth:
  method: privateKeyJwt
  clientId: $CLIENT_ID
  signingKey:
    file: /path/to/client-assertion-key.pem
  alg: ES256
  kid: my-client-key
  assertionAudience: https://idp.example.com/oauth2/v1/token
```
{{% /tab %}}
{{< /tabs >}}

### Подпись утверждения клиента закрытым ключом {#sign-the-client-assertion-with-a-private-key}

Используйте `privateKeyJwt`, если сервер авторизации регистрирует клиент с открытым ключом, а не секретом. Сначала зарегистрируйте соответствующий открытый ключ или сертификат на сервере авторизации, затем укажите закрытый ключ в `signingKey`. Этот метод часто требуется конфиденциальным клиентам, которые не должны хранить общий секрет. Его поддерживают, в частности, Okta и Microsoft Entra.

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Поле | Описание |
| -- | -- |
| `clientId` | Обязательный идентификатор клиента, представляющий agentgateway на сервере авторизации. |
| `signingKey` | Обязательный закрытый ключ RSA или EC в формате PEM: текст PEM или `{file: <path>}`. |
| `assertionAudience` | Обязательное утверждение `aud`. Большинство серверов требует URL самой конечной точки токенов. |
| `alg` | Алгоритм подписи JWS: `RS256` (по умолчанию), `RS384`, `RS512`, `PS256`, `ES256` или `ES384`. Алгоритм должен соответствовать семейству ключа: для `RS` и `PS` нужен RSA, для `ES` — EC. |
| `kid` | Необязательный заголовок `kid`, добавляемый к утверждению. Задайте, если сервер авторизации регистрирует несколько ключей клиента. |
| `certificate` | Необязательная цепочка сертификатов X.509 в формате PEM, начиная с конечного сертификата. Задайте для сервера, проверяющего утверждение по сертификату, а не отдельному ключу. |
| `certificateHeader` | Заголовок сертификата JWS, формируемый agentgateway из `certificate`. Обязателен при заданном `certificate`. |

> [!NOTE]
> Метод `privateKeyJwt` отличается от метода аутентификации в бэкенде `jwtSign`. Оба подписывают JWT вашим закрытым ключом и используют общую реализацию, но `privateKeyJwt` аутентифицирует agentgateway на конечной точке токенов, а [`jwtSign`]({{< link-hextra path="/documentation/configuration/security/backend-authn/jwt-sign/" >}}) отправляет подписанный JWT самому бэкенду.

Перед использованием метода учитывайте две особенности.

* **Здесь имена методов записываются в camelCase.** Пользовательские ресурсы Kubernetes используют PascalCase: `ClientSecretBasic`, `ClientSecretPost` и `PrivateKeyJwt`. Agentgateway отклоняет запись PascalCase.
* **Открытый ключ конечного сертификата `certificate` должен соответствовать `signingKey`.** Несоответствие записывается в журнал, но не препятствует загрузке конфигурации. Поэтому ошибка проявляется как отклонённое утверждение на конечной точке токенов, а не как ошибка запуска.{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}} Если `clientSecret`, `signingKey` или `certificate` задано как `{file: <path>}`, agentgateway отслеживает файл и перезагружает конфигурацию при изменении. Для ротации заменяйте файл ключа и файл сертификата вместе: перезагрузка между заменами лишь запишет несоответствие в журнал.{{< /version >}}
