---
title: Аутентификация JWT
weight: 15
description: "Проверяйте JWT входящих запросов с помощью JWKS и настроенных издателей."
---

Применяется к: {{< badge content="Слушатель" path="/documentation/configuration/listeners/">}} {{< badge content="Маршрут" path="/documentation/configuration/routes/">}}

{{< reuse "agw-docs/snippets/config-styles-note.md" >}}

{{< gloss "JWT (JSON Web Token)" >}}Токены JWT{{< /gloss >}} во входящих запросах можно проверять.

Для аутентификации JWT нужны следующие параметры:

* **issuer** проверяет, что токен выдан указанным издателем (`iss`). Agentgateway отклоняет токены другого издателя и токены без утверждения `iss`.
* **audiences** содержит разрешённые значения аудитории (`aud`). Утверждение `aud` токена должно содержать хотя бы одно из этих значений. Не задавайте поле для приёма любой аудитории. Пустой список также разрешает любую аудиторию; непустой отклоняет токены без `aud`.
* **jwks** задаёт список открытых ключей для проверки.

Если политика `jwtAuth` содержит несколько записей `providers`, agentgateway по порядку проверяет провайдеров, чей `issuer` совпадает с `iss` токена, а JWKS содержит его `kid`. Токен принимается первым провайдером, успешно проверившим подпись и утверждения. Поэтому разные издатели могут публиковать одинаковый `kid`, а несколько провайдеров могут использовать одного издателя, например с разными `audiences`.

Если токен содержит утверждение начала действия (`nbf`), agentgateway отклоняет его, когда `nbf` более чем на 60 секунд в будущем. По умолчанию `nbf` необязательно. Для обязательной проверки наличия добавьте `nbf` в `requiredClaims`.

> [!IMPORTANT]
> В версии 1.4 и ранее настроенный издатель проверялся только при наличии `iss`, а непустой список `audiences` — только при наличии `aud`. Токены без этих утверждений проходили проверку. Начиная с версии 1.5 соответствующие утверждения обязательны, и токены без них отклоняются. Настройка `requiredClaims: []` не возвращает прежнее поведение: она убирает только добавленные вами требования, а не требования из `issuer` и `audiences`. Если клиент отправляет токены без `aud`, удалите поле `audiences`, а не очищайте `requiredClaims`.

Аутентификация поддерживает три режима:
* **Strict**: требуется действительный токен, выданный настроенным издателем.
* **Optional** (по умолчанию): если токен присутствует, он проверяется.
  *Внимание*: этот режим разрешает запросы без токена JWT!
* **Permissive**: запросы никогда не отклоняются. Это полезно для использования утверждений на следующих этапах: авторизации, журналировании и других.
  *Внимание*: этот режим разрешает запросы без токена JWT!

После проверки agentgateway удаляет токен из места, откуда он был прочитан, чтобы бэкенд не получил учётные данные клиента. Две настройки меняют это поведение.

* Задайте `preserveToken: true` в политике `jwtAuth`, чтобы оставить проверенный токен на исходном месте. Это нужно, когда другая политика того же маршрута читает токен из запроса, например [обмен токенами OAuth]({{< link-hextra path="/documentation/configuration/security/backend-authn/token-exchange/standard/" >}}), использующий его как токен субъекта. В маршруте MCP настройка также позволяет `mcpAuthentication` проверить тот же токен после `jwtAuth`.
* Задайте метод `passthrough` для [аутентификации в бэкенде]({{< link-hextra path="/documentation/configuration/security/backend-authn/" >}}) для передачи проверенного токена одному бэкенду. Предпочитайте этот способ, если токен нужен только бэкенду: учётные данные не становятся доступны всем последующим политикам.

Аутентификацию JWT можно настроить через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют ту же политику `jwtAuth`, что и пример **Упрощённая конфигурация (LLM)** на вкладке **Файл конфигурации**.

1. Сохраните JWKS в файл на хосте шлюза, например `./manifests/jwt/pub-key`. Создайте файл до сохранения политики. Иначе сохранение завершится ошибкой `failed to load JWKS`.
2. Создайте конфигурацию с моделью LLM без политики JWT. Политику вы добавите через веб-интерфейс.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   ```
3. Запустите agentgateway с этой конфигурацией.
4. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите плитку **JWT auth**.
5. В разделе **Enforcement** выберите **Strict** в **Validation mode**.
6. В разделе **Signing keys** выберите **Local file** в **JWKS source**. Затем введите `./manifests/jwt/pub-key` в **JWKS file**. Относительный путь отсчитывается от рабочего каталога agentgateway.
7. В разделе **Token validation** заполните следующие поля.
   1. Введите `agentgateway.dev` в **Issuer**.
   2. В **Audiences** введите `test.agentgateway.dev` и нажмите **Add**.
   3. Оставьте значение **Required claims** по умолчанию: `exp`.

   {{< reuse-image src="img/ui-llm-policy-jwt-auth.png" srcDark="img/ui-llm-policy-jwt-auth-dark.png" alt="Панель аутентификации JWT с локальным файлом JWKS, издателем agentgateway.dev и аудиторией test.agentgateway.dev" >}}

8. Нажмите **Save policy**.

Веб-интерфейс также записывает пустое поле `jwtValidationOptions`, сохраняя обязательные утверждения по умолчанию. Форма поддерживает одного издателя. Для нескольких записей `providers` используйте значок **Raw** (`<>`) в заголовке панели или вкладку **Файл конфигурации**.

Политику JWT также можно добавить в **MCP** > **Policies** или в разделе **Gateway policies** шлюза в **Traffic** > **Gateways**.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    jwtAuth:
      mode: strict
      issuer: agentgateway.dev
      audiences: [test.agentgateway.dev]
      jwks:
        # Relative to the folder the binary runs from, not the config file
        file: ./manifests/jwt/pub-key
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    jwtAuth:
      mode: strict
      issuer: agentgateway.dev
      audiences: [test.agentgateway.dev]
      jwks:
        # Relative to the folder the binary runs from, not the config file
        file: ./manifests/jwt/pub-key
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
    jwtAuth:
      mode: strict
      issuer: agentgateway.dev
      audiences: [test.agentgateway.dev]
      jwks:
        # Relative to the folder the binary runs from, not the config file
        file: ./manifests/jwt/pub-key
routes:
- backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}

Часто `jwtAuth` используют вместе с `authorization`, передавая `claims` проверенного JWT.
Например:

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия добавляют политику `authorization` из примера **Упрощённая конфигурация (LLM)** на вкладке **Файл конфигурации**. Сначала добавьте `jwtAuth` через плитку **JWT auth**. Инструкции см. на вкладке **UI** выше на этой странице.

1. Откройте [http://localhost:15000/ui/llm/policies](http://localhost:15000/ui/llm/policies) (**LLM** > **Policies**) и нажмите плитку **Authorization**.
2. Нажмите **Add rule**. Оставьте действие **Allow**.
3. Замените пример выражением `request.path == "/admin" && jwt.groups.contains("admins")`.

   {{< reuse-image src="img/ui-llm-policy-jwt-authorization.png" srcDark="img/ui-llm-policy-jwt-authorization-dark.png" alt="Панель политики авторизации с одним правилом allow для пути /admin и группы admins" >}}

4. Нажмите **Save policy**.

В **MCP** > **Policies** добавьте те же две политики. Для примера **На основе маршрутов** добавьте **JWT auth** в раздел **Gateway policies** шлюза. Затем добавьте **Authorization** в раздел **Route policies** именованного маршрута.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< tabs >}}
{{< tab name="Упрощённая конфигурация (LLM)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  policies:
    jwtAuth:
      mode: strict
      issuer: agentgateway.dev
      audiences: [test.agentgateway.dev]
      jwks:
        file: ./manifests/jwt/pub-key
    authorization:
      rules:
      - allow: 'request.path == "/admin" && jwt.groups.contains("admins")'
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```
{{< /tab >}}
{{< tab name="Упрощённая конфигурация (MCP)" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    jwtAuth:
      mode: strict
      issuer: agentgateway.dev
      audiences: [test.agentgateway.dev]
      jwks:
        file: ./manifests/jwt/pub-key
    authorization:
      rules:
      - allow: 'request.path == "/admin" && jwt.groups.contains("admins")'
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{< /tab >}}
{{< tab name="На основе маршрутов" >}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
    jwtAuth:
      mode: strict
      issuer: agentgateway.dev
      audiences: [test.agentgateway.dev]
      jwks:
        file: ./manifests/jwt/pub-key
routes:
- policies:
    authorization:
      rules:
      - allow: 'request.path == "/admin" && jwt.groups.contains("admins")'
  backends:
  - host: localhost:8080
```
{{< /tab >}}
{{< /tabs >}}
{{% /tab %}}
{{< /tabs >}}