Направляйте сетевой трафик [Devin Desktop](https://devin.ai/desktop), редактора кода с ИИ от Cognition (ранее Windsurf), через agentgateway в качестве исходящего прокси.

## О Devin Desktop и agentgateway {#about-devin-desktop-and-agentgateway}

Devin Desktop отправляет запросы к моделям в сервис Cognition. Его нельзя направить к собственной LLM или маршруту LLM в agentgateway. Вместо этого Devin Desktop может передавать весь трафик через HTTP-прокси, задаваемый в настройке **Http: Proxy**.

Используйте agentgateway как такой прокси, чтобы видеть и контролировать назначения соединений Devin Desktop. Например, ваша сеть может разрешать исходящий трафик только через утверждённый прокси.

В качестве прокси agentgateway получает запрос HTTP `CONNECT` для каждого назначения Devin Desktop. Agentgateway может требовать учётные данные прокси, записывать каждое назначение в журнал и ограничивать доступные назначения. Трафик остаётся зашифрованным от конца до конца. Подробнее о режимах прокси см. [Исходящий прокси]({{< link-hextra path="/documentation/configuration/egress-proxy/" >}}).

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Установите [Devin Desktop](https://devin.ai/desktop).

## Настройка agentgateway как прокси {#configure-agentgateway-as-a-proxy}

Следующий пример настраивает прокси, в котором Devin Desktop должен пройти аутентификацию перед доступом к любому назначению. Для простоты используется базовая аутентификация с примером имени пользователя `devin` и паролем `secretpw`. Она передаёт пароль в кодировке base64 без шифрования, поэтому применяйте её только при работе Devin Desktop и agentgateway на одном компьютере или в доверенной сети. Для своей конфигурации замените учётные данные или используйте принятый в организации способ аутентификации.

1. Создайте базу пользователей в формате htpasswd с учётными данными прокси для Devin Desktop.
   ```sh
   printf 'devin:%s\n' "$(openssl passwd -apr1 'secretpw')" > htpasswd.txt
   ```

2. Создайте файл конфигурации, принимающий запросы `CONNECT` на порту 3000 и требующий учётные данные прокси.
   ```yaml
   cat <<EOF > devin-proxy.yaml
   # yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     connect:
       mode: route
   binds:
   - port: 3000
     listeners:
     - name: connect
       protocol: HTTP
       policies:
         basicAuth:
           htpasswd:
             file: htpasswd.txt
           mode: strict
           realm: agentgateway-egress
           authorizationLocation:
             header:
               name: proxy-authorization
               prefix: "Basic "
       routes:
       - name: devin-egress
         backends:
         - dynamic: {}
   EOF
   ```

   {{% reuse "agw-docs/snippets/review-table.md" %}}

   | Параметр | Описание |
   | -- | -- |
   | `frontendPolicies.connect.mode` | Укажите `route`, чтобы запросы `CONNECT` проходили сопоставление маршрутов и к ним применялись политики HTTP, например `basicAuth`. |
   | `basicAuth` | Требует учётные данные прокси из `htpasswd.txt`. При чтении из заголовка `proxy-authorization` agentgateway отвечает требованием аутентификации `407`, которое Devin Desktop показывает как диалог входа на прокси. |
   | `routes[].backends[].dynamic` | Подключается к назначению запроса `CONNECT`. У маршрута нет `hostnames`, поэтому разрешены все назначения. Об ограничениях см. [Ограничение назначений](#restrict-destinations). |

3. Запустите agentgateway.
   ```sh
   agentgateway -f devin-proxy.yaml
   ```

4. В другом терминале убедитесь, что запрос без учётных данных требует аутентификацию. Флаг `--verbose` обязателен, поскольку ответ прокси отличается от ответа, который сообщает `curl`.
   ```sh
   curl --verbose --proxy http://127.0.0.1:3000 --head https://example.com/
   ```

   Пример вывода:
   ```console
   < HTTP/1.1 407 Proxy Authentication Required
   < proxy-authenticate: Basic realm="agentgateway-egress"
   * CONNECT tunnel failed, response 407
   ```

5. Убедитесь, что запрос с учётными данными достигает назначения.
   ```sh
   curl --proxy http://127.0.0.1:3000 --proxy-user devin:secretpw --head https://example.com/
   ```

   Пример вывода:
   ```console
   HTTP/1.1 200 OK
   ```

## Настройка Devin Desktop {#configure-devin-desktop}

Подробнее см. [документацию прокси Devin Desktop](https://docs.devin.ai/desktop/troubleshooting/windsurf-proxy-configuration).

1. Откройте настройки Devin Desktop.
   - **macOS**: `Cmd + ,` or **Devin Desktop** > **Settings**
   - **Windows/Linux**: `Ctrl + ,` or **File** > **Preferences** > **Settings**

2. Найдите **Http: Proxy** и введите URL прокси agentgateway.

   ```
   http://127.0.0.1:3000
   ```

3. Сохраните настройки и перезапустите Devin Desktop.

4. Когда Devin Desktop покажет диалог входа на прокси, введите его учётные данные, например `devin` и `secretpw`.

## Проверка соединения {#verify-the-connection}

1. Отправьте сообщение в чате Devin Desktop, например «проверка». Devin Desktop ответит как обычно.

2. В терминале agentgateway убедитесь, что журнал содержит запросы `CONNECT` от Devin Desktop с `http.status=200`. Поле `http.host` указывает назначение.

   ```console
   info	request gateway=default/default listener=connect route=default/devin-egress ... http.method=CONNECT http.host=<destination> http.path=/ http.version=HTTP/1.1 http.status=200 protocol=http
   ```

## Ограничение назначений {#restrict-destinations}

Чтобы разрешить только нужные Devin Desktop назначения, перечислите их в поле маршрута `hostnames`. Используйте значения `http.host` из журнала agentgateway в предыдущем разделе. Запрос `CONNECT` к любому другому назначению отклоняется с ответом `404`.

```yaml
      routes:
      - name: devin-egress
        hostnames:
        - <destination-1>
        - <destination-2>
        backends:
        - dynamic: {}
```

После обновления Devin Desktop может подключаться к новым назначениям. Если приложение перестало работать, найдите отклонённые запросы `CONNECT` в журнале agentgateway и добавьте их хосты в список.
