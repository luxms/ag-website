С помощью {{< reuse "agw-docs/snippets/agentgateway.md" >}} можно направлять запросы непосредственно в среду выполнения агента [Amazon Bedrock AgentCore](https://aws.amazon.com/bedrock/agentcore/) через бэкенд `aws.agentCore`. Отдельный прокси, собственный код или AWS SDK не нужны.

{{< reuse "agw-docs/snippets/kgateway-callout.md" >}}

## Об AWS Bedrock AgentCore {#about}

Amazon Bedrock AgentCore размещает развёрнутых агентов, каждый со своей конечной точкой вызова. Для доступа укажите Amazon Resource Name (ARN) среды в бэкенде `aws.agentCore`. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} выводит все параметры подключения из ARN, поэтому самостоятельно строить адрес или кодировать ARN не требуется.

Для ARN формата `arn:aws:bedrock-agentcore:<region>:<account-id>:runtime/<runtime-id>` {{< reuse "agw-docs/snippets/agentgateway.md" >}} выполняет следующее:

* Подключается к `bedrock-agentcore.<region>.amazonaws.com` на порту 443 через TLS с системным хранилищем доверенных сертификатов.
* Заменяет путь запроса на `/runtimes/<url-encoded-ARN>/invocations`.
* Подписывает запрос AWS Signature Version 4 (SigV4) с именем сервиса подписи `bedrock-agentcore`, если политика аутентификации бэкенда не переопределяет подпись.

Элемент сервиса ARN должен быть `bedrock-agentcore`. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} отклоняет другие ARN при загрузке конфигурации.

> [!NOTE]
> AgentCore полностью идентифицирует среду по ARN, а путь запроса заменяется целиком. Добавленный клиентом подпуть, например `/agentcore/my-agent`, отбрасывается: запрос всё равно попадает в среду с ARN бэкенда. Для нескольких сред создайте отдельные бэкенд и маршрут для каждой. Для другой версии или конечной точки той же среды задайте `qualifier`.

### Аутентификация {#authentication}

Среды AgentCore поддерживают два режима аутентификации, выбираемых при развёртывании в AWS. Оба работают с бэкендом `aws.agentCore`.

{{< tabs >}}
{{% tab name="IAM (SigV4)" %}}
IAM (SigV4) используется по умолчанию и не требует политики. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} подписывает запросы с помощью [стандартной цепочки учётных данных AWS](https://docs.aws.amazon.com/sdkref/latest/guide/access.html) из окружения: переменных, общего файла учётных данных или профиля экземпляра. Чтобы принять роль перед подписью или использовать явный ключ доступа, задайте политику `backendAuth.aws`. Все параметры AWS описаны в разделе [Аутентификация AWS в бэкенде]({{< link-hextra path="/documentation/configuration/security/backend-authn/providers/aws/" >}}).
{{% /tab %}}
{{% tab name="Авторизация JWT" %}}
Среда AgentCore проверяет токен OIDC Bearer каждого запроса. Для этого режима задайте политику `backendAuth.key` на бэкенде. Она заменяет подпись SigV4: запросы передают токен вместо подписи.

Режим работает, только если среда AgentCore развёрнута с **Inbound Auth**, принимающим JSON Web Tokens; в AWS это называется `customJWTAuthorizer`. Параметры авторизатора `discoveryUrl` и список `allowedClients` должны соответствовать токену. Издатель токена (`iss`) должен соответствовать пулу пользователей URL обнаружения, а идентификатор клиента должен входить в `allowedClients`. Inbound Auth настраивается при развёртывании среды в AWS, а не на шлюзе. Подробнее см. [документацию AgentCore Identity](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html).

В отличие от учётных данных SigV4, JWT имеет срок действия. Читайте токен из файла для ротации без перезапуска, как на [шаге 1](#backend).
{{% /tab %}}
{{< /tabs >}}

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Разверните среду агента Amazon Bedrock AgentCore в своём аккаунте AWS и получите ARN. О создании и развёртывании см. [документацию Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/).
3. Получите учётные данные для [режима аутентификации](#authentication) среды.
   {{< tabs >}}
{{% tab name="IAM (SigV4)" %}}
Для **IAM (SigV4)** предоставьте {{< reuse "agw-docs/snippets/agentgateway.md" >}} учётные данные AWS с правом вызова среды. Цепочка читает переменные окружения, `~/.aws/config` и `~/.aws/credentials`, токен веб-удостоверения, учётные данные контейнера и IMDSv2, останавливаясь на первом источнике, вернувшем данные.
{{% /tab %}}
{{% tab name="Авторизация JWT" %}}
Для **JWT-авторизатора**, например Amazon Cognito, среда AgentCore должна быть развёрнута с Inbound Auth для JSON Web Tokens, правильным URL обнаружения и разрешённым идентификатором клиента поставщика токенов. Также нужен действительный токен OIDC Bearer, принимаемый авторизатором среды.

Для Amazon Cognito используйте **токен доступа** (`AuthenticationResult.AccessToken`), а не ID-токен. AgentCore проверяет утверждение `client_id` по `allowedClients` среды. Cognito помещает идентификатор клиента в утверждение `client_id` токена доступа, но в `aud` ID-токена, поэтому ID-токен отклоняется из-за несовпадения `client_id`.
{{% /tab %}}
   {{< /tabs >}}

## Шаг 1. Настройте бэкенд AgentCore {#backend}

Создайте файл конфигурации с маршрутом к среде AgentCore. Параметры `aws.agentCore` указывают вызываемую среду, а конфигурация зависит от её [режима аутентификации](#authentication).

{{< tabs >}}
{{% tab name="IAM (SigV4)" %}}
1. Создайте файл с бэкендом `aws.agentCore` без политики аутентификации. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} подписывает запросы SigV4 с учётными данными окружения. Замените `agentRuntimeArn` на ARN вашей среды.

   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
   routes:
   - matches:
     - path:
         pathPrefix: /agentcore
     backends:
     - aws:
         agentCore:
           agentRuntimeArn: arn:aws:bedrock-agentcore:us-west-2:111122223333:runtime/my-agent-runtime
   EOF
   ```

2. Запустите {{< reuse "agw-docs/snippets/agentgateway.md" >}} с файлом конфигурации.

   ```sh
   agentgateway -f config.yaml
   ```
{{% /tab %}}
{{% tab name="Авторизация JWT" %}}
1. Сохраните принимаемый авторизатором токен Bearer в файл. Пример записывает токен из переменной окружения `AGENTCORE_JWT`.

   ```sh
   echo -n "$AGENTCORE_JWT" > agentcore-token.jwt
   ```

2. Создайте файл с бэкендом `aws.agentCore` и политикой `backendAuth.key`, читающей токен из файла. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} отправляет токен в заголовке `Authorization` с префиксом `Bearer` вместо подписи SigV4. Замените `agentRuntimeArn` на ARN вашей среды.

   ```yaml
   cat <<'EOF' > config-jwt.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
   routes:
   - matches:
     - path:
         pathPrefix: /agentcore
     backends:
     - aws:
         agentCore:
           agentRuntimeArn: arn:aws:bedrock-agentcore:us-west-2:111122223333:runtime/my-agent-runtime
       policies:
         backendAuth:
           key:
             value:
               file: ./agentcore-token.jwt
   EOF
   ```

3. Запустите {{< reuse "agw-docs/snippets/agentgateway.md" >}} с файлом конфигурации.

   ```sh
   agentgateway -f config-jwt.yaml
   ```

   > [!TIP]
   > Файл по ссылке отслеживается. Для ротации истекающего токена запишите новый в `agentcore-token.jwt`, и {{< reuse "agw-docs/snippets/agentgateway.md" >}} подхватит его без перезапуска. У встроенного строкового значения такого механизма обновления нет.
{{% /tab %}}
{{< /tabs >}}

| Параметр | Описание |
| -- | -- |
| `aws.agentCore.agentRuntimeArn` | ARN вызываемой среды агента AgentCore в формате `arn:aws:bedrock-agentcore:<region>:<account-id>:runtime/<runtime-id>`. {{< reuse "agw-docs/snippets/agentgateway-capital.md" >}} выводит из него конечную точку, регион подписи и путь вызова. |
| `aws.agentCore.qualifier` | Необязателен. Версия среды или квалификатор конечной точки, передаваемый параметром запроса `qualifier`. Если не задан, используется конечная точка `DEFAULT`, как в примере. |
| `policies.backendAuth` | Необязателен. Заменяет подпись SigV4 по умолчанию для бэкенда. Не задавайте его для подписи через цепочку AWS. Для среды с JWT-авторизатором задайте `backendAuth.key.value` как токен, ссылкой `file` или встроенной строкой. Токен передаётся в заголовке `Authorization` с префиксом `Bearer`, если не задан `backendAuth.key.location`. |
| `policies.requestHeaderModifier` | Необязателен. Заголовки перед отправкой запроса бэкенду, например `X-Amzn-Bedrock-AgentCore-Runtime-User-Id` для связывания запросов AgentCore с пользовательской сессией. Если не задан, заголовки передаются без изменений, как в примере. |

Для повторного использования бэкенда AgentCore в нескольких маршрутах перенесите его в запись верхнего уровня `backends` и ссылайтесь по имени. Ссылка включает пространство имён: для пространства по умолчанию нужен начальный слеш.

```yaml
backends:
- name: agentcore
  aws:
    agentCore:
      agentRuntimeArn: arn:aws:bedrock-agentcore:us-west-2:111122223333:runtime/my-agent-runtime
routes:
- matches:
  - path:
      pathPrefix: /agentcore
  backends:
  - backend: /agentcore
```

## Шаг 2. Проверьте подключение {#verify}

1. Отправьте запрос к среде AgentCore через {{< reuse "agw-docs/snippets/agentgateway.md" >}}. Тело зависит от развёрнутого агента. Пример отправляет простой промпт.

   ```sh
   curl -X POST http://localhost:3000/agentcore \
     -H "Content-Type: application/json" \
     -d '{"prompt": "Hello from agentgateway!"}'
   ```

   Пример вывода: агент отвечает в собственном формате данных.

   ```json
   {"result": {"role": "assistant", "content": [{"text": "Hello! How can I help you today?"}]}}
   ```

2. В терминале с {{< reuse "agw-docs/snippets/agentgateway.md" >}} убедитесь, что журнал запроса указывает конечную точку AgentCore для региона среды.

   ```text
   info	request gateway=default/default listener=default route=default/route0 endpoint=bedrock-agentcore.us-west-2.amazonaws.com:443 src.addr=[::1]:49215 http.method=POST http.host=localhost http.path=/agentcore http.version=HTTP/1.1 http.status=200 protocol=http duration=437ms
   ```

3. При ошибке используйте ответ и журнал для различения проблем аутентификации и маршрутизации. Строка журнала с `error=` и `reason=UpstreamFailure` означает, что {{< reuse "agw-docs/snippets/agentgateway.md" >}} завершился с ошибкой до отправки. Ответ с заголовком `x-amzn-requestid` пришёл от AWS.

   | Ответ | Причина |
   | -- | -- |
   | `403` с `The security token included in the request is invalid` | Учётные данные SigV4, полученные {{< reuse "agw-docs/snippets/agentgateway.md" >}}, недействительны. Проверьте первый сработавший источник цепочки. |
   | `403` от JWT-авторизатора | Срок токена истёк либо он не соответствует Inbound Auth среды. Проверьте URL обнаружения, разрешённый идентификатор клиента и использование токена доступа. |
   | `404` с `No endpoint or agent found with qualifier` | ARN или `qualifier` не указывает развёрнутую конечную точку среды. Сообщение указывает использованный квалификатор, равный `DEFAULT` при отсутствии настройки. |
   | `500` с `backend authentication failed` | {{< reuse "agw-docs/snippets/agentgateway.md" >}} вообще не получил учётные данные, поэтому запрос не был подписан. Так сообщается неудачный вызов `assumeRole`. |

## Очистка {#cleanup}

{{< reuse "agw-docs/snippets/cleanup.md" >}}

1. Остановите {{< reuse "agw-docs/snippets/agentgateway.md" >}} в его терминале.

2. Удалите файл конфигурации и файл токена.

   ```sh
   rm -f config.yaml config-jwt.yaml agentcore-token.jwt
   ```
