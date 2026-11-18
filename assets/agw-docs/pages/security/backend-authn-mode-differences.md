## Доступность методов и различия полей {#method-availability-and-field-differences}

Автономный исполняемый файл и Kubernetes настраивают одни и те же возможности, но используют разные имена полей, а в ряде случаев — и разную структуру. Раскройте следующий раздел перед копированием конфигурации из одного режима в другой.

{{% details title="Сравнение автономного бинарного файла и Kubernetes" closed="true" %}}

Поддержка методов в каждом режиме:

| Метод | Автономный режим | Kubernetes |
| -- | -- | -- |
| Статический ключ | `key` | `key` или `secretRef` |
| Сквозная передача | `passthrough` | `passthrough` |
| AWS | `aws` | `aws` |
| Azure | `azure` | `azure` |
| Google Cloud | `gcp` | `gcp` |
| GitHub Copilot | `backendAuth: copilot` | {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x" >}}`ai.provider.copilot` с `policies.auth.secretRef`{{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x" >}}Недоступно{{< /version >}} |
| Подписанный JWT | `jwtSign`, начиная с 1.5.x | `jwtSign`, начиная с 1.5.x |
| Обмен токенами OAuth | `oauthTokenExchange` | `oauthTokenExchange` |
| Cross App Access | `crossAppAccess` | `crossAppAccess` |
| Дополнительные учётные данные | `credentials` | `credentials` |

Различия структуры:

| Параметр | Автономный режим | Kubernetes |
| -- | -- | -- |
| Поле настроек | `policies.backendAuth` | `spec.backend.auth` или `spec.policies.auth` |
| Статический ключ | `key.value`, непосредственно или `{file: <path>}` | `key`, строка непосредственно в конфигурации |
| Учётные данные из Secret | Недоступно. Читайте значение из файла. | `secretRef` |
| Место записи учётных данных | Вложено в метод, например `key.location` | Соседнее поле `auth.location` |
| Методы, принимающие `location` | Все методы, записывающие учётные данные | Только `key`, `secretRef` и `passthrough` |
| Элемент списка `credentials` | `location` и `key` | `location` и `secretRef` |
| Тип токена Google | `accessToken` и `idToken` | `AccessToken` и `IdToken` |
| Источник учётных данных Azure | Вложен в `explicitConfig`; также есть методы `implicit` и `developerImplicit` | Задаётся непосредственно в `azure`; метода `developerImplicit` нет |
| Метод аутентификации клиента OAuth | `clientSecretBasic`, `clientSecretPost` и `privateKeyJwt` | `ClientSecretBasic`, `ClientSecretPost` и `PrivateKeyJwt` |
| Ключ подписи для `jwtSign` | `signingKey`, текст PEM или `{file: <path>}` | `signingKeyRef`, ссылка на Secret |

Регистр символов проверяется и влияет на работу. Автономный исполняемый файл отклоняет `AccessToken`, а пользовательские ресурсы — `accessToken`. Неверный регистр приводит к ошибке проверки, а не к использованию значения по умолчанию.

{{% /details %}}
