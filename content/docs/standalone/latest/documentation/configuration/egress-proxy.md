---
title: Исходящий прокси
weight: 37
description: "Запустите agentgateway как HTTP CONNECT прокси для контроля доступных клиентам адресов назначения."
---

Agentgateway может выступать HTTP CONNECT прокси для исходящего трафика. Клиенты указывают agentgateway в настройках прокси, а шлюз решает, какие адреса назначения им доступны.

## Об исходящем прокси {#about-the-egress-proxy}

Клиент выбирает прокси через стандартную переменную среды, которую поддерживает большинство инструментов.

```sh
export HTTPS_PROXY=http://127.0.0.1:3000
```

Затем клиент отправляет `CONNECT <host>:443` в agentgateway вместо прямого подключения. Обработка зависит от выбранного режима CONNECT.

| Аспект | Режим туннеля | Режим маршрута |
| -- | -- | -- |
| Конфигурация | `tunnelProtocol: connect` в привязке | `frontendPolicies.connect.mode: route` |
| Сопоставление назначения | TLS SNI через имена хостов `tcpRoutes` | Authority запроса CONNECT через `hostnames` маршрута |
| Политики HTTP действуют на CONNECT | Нет | Да |
| Аутентификация клиента | Недоступна | Доступна через `basicAuth` |
| Отказ для запрещённого назначения | Ошибка TLS после установления туннеля | Ответ `404` на CONNECT |
| Завершение TLS для выбранных имён | Да | Нет |

Режимы не заменяют друг друга. Туннель даёт контроль по SNI и возможность завершать TLS, а режим маршрута — механизм политик HTTP, включая аутентификацию клиента.

Передача через вышестоящий прокси запросов самого agentgateway, например получения JWKS, описана в разделе [Прокси служебных запросов]({{< link-hextra path="/documentation/configuration/callout-proxy/" >}}).

> [!NOTE]
> Политики слушателя привязки `tunnelProtocol: connect` не действуют на CONNECT: режим туннеля обрабатывает запрос до выбора маршрута. Для аутентификации клиентов используйте режим маршрута.

Динамические бэкенды по умолчанию отклоняют подключения к loopback- и link-local-адресам. Проверка действует в обоих режимах. В режиме маршрута запрос CONNECT к запрещённому адресу завершается ответом `403`. См. [«Loopback- и link-local-адреса»](#loopback-destinations).

## Перед началом {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Список разрешённых адресов без расшифровки трафика {#allowlist-destinations-without-decrypting-traffic}

Используйте эту схему для ограничения исходящего HTTPS по имени хоста с сохранением сквозного шифрования. Agentgateway читает TLS SNI для маршрутизации и передаёт зашифрованное соединение без расшифровки.

1. Создайте конфигурацию приёма CONNECT на порту 3000 со списком разрешённых имён хостов.
   ```yaml
   cat <<EOF > egress.yaml
   # yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
   binds:
   - port: 3000
     tunnelProtocol: connect
     listeners: []
   gateways:
     secure:
       port: 443
       listeners:
       - name: public-egress
         hostname: "*"
         protocol: TLS
   tcpRoutes:
   - name: public-egress-allowlist
     gateways: secure/public-egress
     hostnames:
     - pypi.org
     - files.pythonhosted.org
     backends:
     - dynamic: {}
   EOF
   ```

   {{% reuse "agw-docs/snippets/review-table.md" %}}

   | Параметр | Описание |
   | -- | -- |
   | `binds[].tunnelProtocol` | Задайте `connect`, чтобы привязка принимала HTTP CONNECT. Другие значения: `direct` (по умолчанию), `proxy`, `hboneWaypoint` и `hboneGateway`. |
   | `binds[].listeners` | Пусто: туннелируемый трафик обрабатывается записью `gateways`, а не слушателем этой привязки. |
   | `gateways.secure.listeners[].protocol` | Задайте `TLS` для проверки имени SNI без завершения соединения. |
   | `tcpRoutes[].hostnames` | Разрешённые клиентам адреса назначения. Без совпадающей записи для адреса нет маршрута. |
   | `backends[].dynamic` | Отправляет соединение на имя хоста из SNI по исходному порту назначения. |

2. Запустите agentgateway.
   ```sh
   agentgateway -f egress.yaml
   ```

3. В другом терминале проверьте доступ к разрешённому адресу.
   ```sh
   curl --proxy http://127.0.0.1:3000 --head https://pypi.org/
   ```

   Пример вывода:
   ```console
   HTTP/1.1 200 OK
   ```

4. Убедитесь, что адрес вне списка разрешений отклоняется.
   ```sh
   curl --proxy http://127.0.0.1:3000 --head https://example.com/
   ```

   Пример вывода:
   ```console
   curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to example.com:443
   ```

   > [!IMPORTANT]
   > Туннель CONNECT устанавливается до проверки назначения, поэтому клиент видит ошибку TLS вместо отказа прокси. Для отказа непосредственно на прокси используйте режим маршрута из раздела [Обязательная аутентификация клиента](#require-client-authentication).

Менеджеры пакетов часто загружают файлы с нескольких хостов. Добавьте адреса артефактов и перенаправлений, например `files.pythonhosted.org`, а не только основной сайт.

### Перенаправление разрешённого имени на другой адрес {#send-a-permitted-hostname-to-a-different-destination}

Для перенаправления разрешённого имени задайте выражение динамической цели TCP. Оно должно возвращать строку `host:port`.

```yaml
tcpRoutes:
- hostnames:
  - pypi.org
  backends:
  - dynamic:
      target: 'destination.hostname == "pypi.org" ? "mirror.example.com:8443" : destination.hostname + ":" + string(destination.port)'
```

Выражения целей TCP могут использовать `destination.hostname`, `destination.address`, `destination.port` и `source.*`. Эта форма действует только для `tcpRoutes`. Динамический бэкенд не допускается как назначение вызова политики.

## Обязательная аутентификация клиента {#require-client-authentication}

Используйте схему для ограничения доступа к прокси известными клиентами. Режим маршрута направляет CONNECT через обычное сопоставление маршрутов, позволяя применять политики HTTP, например `basicAuth`.

1. Создайте базу пользователей в формате htpasswd.
   ```sh
   printf 'egressuser:%s\n' "$(openssl passwd -apr1 'secretpw')" > htpasswd.txt
   ```

2. Создайте конфигурацию с режимом маршрута и обязательными учётными данными.
   ```yaml
   cat <<EOF > egress-auth.yaml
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
       - name: egress-allowlist
         hostnames:
         - pypi.org
         - files.pythonhosted.org
         backends:
         - dynamic: {}
   EOF
   ```

   {{% reuse "agw-docs/snippets/review-table.md" %}}

   | Параметр | Описание |
   | -- | -- |
   | `frontendPolicies.connect.mode` | Задайте `route` для сопоставления CONNECT с маршрутами. Другие значения: `tunnel`, соответствующее режиму туннеля, и `deny`, запрещающее CONNECT. |
   | `basicAuth.htpasswd` | База пользователей, заданная непосредственно или загруженная из файла. |
   | `basicAuth.mode` | Задайте `strict` для обязательных действительных учётных данных. По умолчанию `optional`: данные проверяются при наличии, но запросы без них разрешены. |
   | `basicAuth.realm` | Область аутентификации, возвращаемая agentgateway в запросе учётных данных. |
   | `basicAuth.authorizationLocation` | Задайте заголовок `proxy-authorization`. Чтение данных из него заставляет agentgateway отвечать `407` и `Proxy-Authenticate` вместо `401` и `WWW-Authenticate`. |
   | `routes[].hostnames` | Разрешённые адреса назначения, сопоставляемые с authority запроса CONNECT. |

3. Запустите agentgateway.
   ```sh
   agentgateway -f egress-auth.yaml
   ```

4. Убедитесь, что запрос без данных получает требование аутентификации. Нужен `--verbose`: ответ прокси не совпадает с ответом, который показывает `curl`.
   ```sh
   curl --verbose --proxy http://127.0.0.1:3000 --head https://pypi.org/
   ```

   Пример вывода:
   ```console
   * CONNECT tunnel: HTTP/1.1 negotiated
   < HTTP/1.1 407 Proxy Authentication Required
   < proxy-authenticate: Basic realm="agentgateway-egress"
   * CONNECT tunnel failed, response 407
   ```

5. Проверьте, что запрос с учётными данными достигает разрешённого адреса.
   ```sh
   curl --proxy http://127.0.0.1:3000 --proxy-user egressuser:secretpw --head https://pypi.org/
   ```

   Пример вывода:
   ```console
   HTTP/1.1 200 OK
   ```

6. Убедитесь, что адрес вне списка отклоняется даже для аутентифицированного клиента. Agentgateway возвращает `404` на CONNECT, поскольку нет совпадающего маршрута.
   ```sh
   curl --verbose --proxy http://127.0.0.1:3000 --proxy-user egressuser:secretpw --head https://example.com/
   ```

   Пример вывода:
   ```console
   * CONNECT tunnel: HTTP/1.1 negotiated
   < HTTP/1.1 404 Not Found
   * CONNECT tunnel failed, response 404
   ```

> [!TIP]
> Ответ прокси не совпадает с ответом, который показывает `curl`. При отказе прокси `curl` выводит HTTP-статус `000` и завершается с кодом `56`. Ответы `407` и `404` видны только с `--verbose`.

## Завершение TLS для выбранных имён хостов {#terminate-tls-for-selected-hostnames}

Используйте эту схему, если большинство соединений должны сохранять сквозное шифрование, а отдельные имена должен обслуживать сам agentgateway. Схема использует режим туннеля и HTTPS-слушатели для имён с завершением TLS на agentgateway.

1. Создайте центр сертификации и сертификат для имён хостов, обслуживаемых agentgateway.
   ```sh
   openssl req -x509 -newkey rsa:2048 -nodes -keyout ca-key.pem -out ca-cert.pem -days 30 \
     -subj "/CN=agentgateway egress CA"
   openssl req -newkey rsa:2048 -nodes -keyout key.pem -out csr.pem -subj "/CN=egress"
   printf "subjectAltName=DNS:llm.example.com,DNS:static.example.com\n" > san.ext
   openssl x509 -req -in csr.pem -CA ca-cert.pem -CAkey ca-key.pem -CAcreateserial \
     -out cert.pem -days 30 -extfile san.ext
   ```

   > [!WARNING]
   > Этот центр сертификации предназначен для локальных проверок. Не распространяйте его за пределы тестового окружения. Создайте и защитите центр сертификации, подходящий вашей среде.

2. Создайте конфигурацию, завершающую TLS для двух имён и пропускающую остальные разрешённые имена без изменений.
   ```yaml
   cat <<EOF > egress-conditional.yaml
   # yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
   binds:
   - port: 3000
     tunnelProtocol: connect
     listeners: []
   gateways:
     secure:
       port: 443
       listeners:
       - name: llm
         hostname: llm.example.com
         protocol: HTTPS
         tls:
           cert: cert.pem
           key: key.pem
       - name: direct-response
         hostname: static.example.com
         protocol: HTTPS
         tls:
           cert: cert.pem
           key: key.pem
       - name: public-egress
         hostname: "*"
         protocol: TLS
   tcpRoutes:
   - name: public-egress-allowlist
     gateways: secure/public-egress
     hostnames:
     - pypi.org
     - files.pythonhosted.org
     backends:
     - dynamic: {}
   routes:
   - name: static-response
     gateways: secure/direct-response
     policies:
       directResponse:
         status: 200
         body: hello from agentgateway
   llm:
     gateways: secure/llm
     models:
     - name: smart
       provider: openAI
       params:
         model: gpt-5.5
   EOF
   ```

   Слушатель с именем `*` сопоставляется последним: для двух явных имён TLS завершается, а остальные разрешённые соединения проходят зашифрованными.

3. Запустите agentgateway. Маршрутам LLM нужен ключ провайдера, но список моделей обрабатывается локально без обращения к нему.
   ```sh
   OPENAI_API_KEY=dummy agentgateway -f egress-conditional.yaml
   ```

4. Убедитесь, что разрешённый публичный адрес по-прежнему доступен без изменений.
   ```sh
   curl --proxy http://127.0.0.1:3000 --head https://pypi.org/
   ```

   Пример вывода:
   ```console
   HTTP/1.1 200 OK
   ```

5. Проверьте имя хоста, возвращающее настроенный ответ.
   ```sh
   curl --proxy http://127.0.0.1:3000 --cacert ca-cert.pem https://static.example.com/
   ```

   Пример вывода:
   ```console
   hello from agentgateway
   ```

6. Убедитесь, что хост LLM предоставляет настроенный каталог моделей.
   ```sh
   curl --proxy http://127.0.0.1:3000 --cacert ca-cert.pem https://llm.example.com/v1/models
   ```

   Пример вывода:
   ```json
   {"data":[{"id":"smart","object":"model","created":1787773708,"owned_by":"openai"}],"object":"list"}
   ```

## Проверка всего трафика HTTPS {#inspect-all-https-traffic}

Используйте схему для применения политик HTTP ко всем исходящим запросам. Agentgateway выдаёт сертификат для каждого запрошенного имени от предоставленного вами центра сертификации, затем открывает отдельное TLS-соединение к назначению.

1. Создайте конфигурацию, завершающую каждый поток HTTPS с динамическим сертификатом.
   ```yaml
   cat <<EOF > egress-inspect.yaml
   # yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
   binds:
   - port: 3000
     tunnelProtocol: connect
     listeners: []
   - port: 443
     mode: internal
     listeners:
     - protocol: HTTPS
       tls:
         mode: dynamicCa
         cert: ca-cert.pem
         key: ca-key.pem
       routes:
       - backends:
         - dynamic: {}
           policies:
             backendTLS: {}
         policies:
           transformations:
             request:
               set:
                 x-agentgateway-req-message: "'Hello from agentgateway!'"
             response:
               set:
                 x-agentgateway-resp-message: "'Hello from agentgateway!'"
   EOF
   ```

   {{% reuse "agw-docs/snippets/review-table.md" %}}

   | Параметр | Описание |
   | -- | -- |
   | `binds[].mode` | Задайте `internal` для маршрутизации без открытия сокета слушателя на порту 443. По умолчанию `standard` привязывает порт. |
   | `tls.mode` | Задайте `dynamicCa`, чтобы `cert` и `key` представляли центр сертификации, выдающий конечный сертификат для каждого имени. По умолчанию `static` трактует их как конечный сертификат. |
   | `backendTLS` | Восстанавливает TLS для исходящего запроса после завершения клиентского соединения в agentgateway. |
   | `transformations` | Показывает, что политики HTTP теперь применяются. Замените нужными вам политиками. |

2. Запустите agentgateway.
   ```sh
   agentgateway -f egress-inspect.yaml
   ```

3. Отправьте запрос к конечной точке, возвращающей заголовки запроса, указав доверие центру сертификации.
   ```sh
   curl --proxy http://127.0.0.1:3000 --cacert ca-cert.pem --include https://httpbingo.org/headers
   ```

   Заголовки ответа содержат заголовок, добавленный политикой ответа:
   ```console
   x-agentgateway-resp-message: Hello from agentgateway!
   ```

   Тело ответа показывает заголовок, добавленный политикой запроса в запрос к серверу:
   ```console
   "X-Agentgateway-Req-Message": [
     "Hello from agentgateway!"
   ]
   ```

> [!WARNING]
> В этой конфигурации нет списка разрешённых имён, поэтому доступны все адреса HTTPS. Для ограничения добавьте `hostnames` маршрутов или объедините схему с одним из списков разрешений этой страницы.

## Выбор схемы {#choose-a-pattern}

* Для ограничения исходящего трафика по имени с сохранением шифрования используйте [список разрешённых адресов без расшифровки](#allowlist-destinations-without-decrypting-traffic).
* Для ограничения круга пользователей прокси используйте [обязательную аутентификацию клиента](#require-client-authentication). Эта схема также отклоняет запрещённые адреса на прокси, а не через ошибку TLS.
* Для обслуживания отдельных имён самим agentgateway со сквозной передачей остальных используйте [завершение TLS для выбранных имён](#terminate-tls-for-selected-hostnames).
* Для применения политик HTTP ко всем исходящим запросам используйте [проверку всего трафика HTTPS](#inspect-all-https-traffic).

Запускайте одну конфигурацию за раз. Каждая конфигурация страницы принимает запросы прокси на порту 3000.

## Адреса обратной петли и локального канала {#loopback-destinations}

Динамический бэкенд использует назначение из запроса. Без ограничений клиенты могли бы обращаться к сервисам хоста шлюза.

Примеры — административный интерфейс `localhost:15000` и сервер облачных метаданных `169.254.169.254`, способный выдавать облачные учётные данные. Это называется подделкой запросов на стороне сервера (SSRF).

Для предотвращения атаки динамический бэкенд запрещает подключения к следующим адресам.

| Тип адреса | IPv4 | IPv6 |
| -- | -- | -- |
| Обратная петля | `127.0.0.0/8` | `::1` |
| Локальный канал, включая сервер облачных метаданных | `169.254.0.0/16` | `fe80::/10` |
| Неопределённый адрес, подключающий к локальному хосту | `0.0.0.0` | `::` |

Область проверки:

* **Проверка после разрешения DNS.** Имена, разрешающиеся в запрещённые адреса, например `localhost`, тоже блокируются. Проверка включает IPv4-отображённые формы, например `::ffff:127.0.0.1`.
* **Частные сети остаются доступны.** Для ограничения диапазонов `10.0.0.0/8` и `192.168.0.0/16` используйте списки разрешений `hostnames` маршрутов.
* **Проверяются только динамические бэкенды.** Бэкенд с фиксированным адресом, например `host: localhost:8080`, по-прежнему подключается к обратной петле.
* **Запросы CONNECT проверяются.** И в режиме туннеля, и в режиме маршрута agentgateway проверяет направленный маршрутом к динамическому бэкенду запрос CONNECT перед подключением к назначению.

Отклонённый запрос завершается ответом `403` с телом `backend not allowed`. В журнале запросов указывается причина `dynamic backend resolved to a prohibited address`.

### Разрешение адресов обратной петли {#allow-dynamic-loopback}

Для разрешения локальных адресов задайте `config.backend.allowDynamicLoopback: true`.

> [!WARNING]
> Настройка действует на все динамические бэкенды конфигурации. Их клиенты могут обращаться к серверу облачных метаданных `169.254.169.254` и всем сервисам хоста шлюза, включая административный интерфейс. Сохраняйте список разрешений `hostnames` на каждом маршруте с динамическим бэкендом.

Сначала следующие шаги проверяют поведение по умолчанию через конечную точку готовности agentgateway на `localhost:15021`.

1. Создайте конфигурацию передачи запросов прокси к `localhost` динамическому бэкенду.
   ```yaml
   cat <<EOF > egress-loopback.yaml
   # yaml-language-server: \$schema={{< reuse "agw-docs/snippets/schema.md" >}}
   binds:
   - port: 3000
     listeners:
     - name: forward
       protocol: HTTP
       routes:
       - name: local-services
         hostnames:
         - localhost
         backends:
         - dynamic: {}
   EOF
   ```

2. Запустите agentgateway.
   ```sh
   agentgateway -f egress-loopback.yaml
   ```

3. В другом терминале отправьте запрос через прокси к конечной точке готовности. Он будет отклонён.
   ```sh
   curl -i --proxy http://127.0.0.1:3000 http://localhost:15021/healthz/ready
   ```

   Пример вывода:
   ```console
   HTTP/1.1 403 Forbidden
   content-type: text/plain
   content-length: 19

   backend not allowed
   ```

   Журнал agentgateway фиксирует причину.
   ```console
   error	request gateway=default/default listener=forward route=default/local-services endpoint=localhost:15021 ... http.status=403 protocol=http error="dynamic backend resolved to a prohibited address" reason=Authorization
   ```

4. Остановите agentgateway. Добавьте `config.backend.allowDynamicLoopback` в начало файла конфигурации.
   ```yaml
   config:
     backend:
       allowDynamicLoopback: true
   ```

   | Параметр | Описание |
   | -- | -- |
   | `config.backend.allowDynamicLoopback` | При `true` разрешает адреса обратной петли, локального канала и неопределённые адреса. По умолчанию `false`. Читается при запуске; после изменения перезапустите agentgateway. |

5. Снова запустите agentgateway.
   ```sh
   agentgateway -f egress-loopback.yaml
   ```

6. Повторите запрос. Теперь прокси передаёт его конечной точке готовности.
   ```sh
   curl -i --proxy http://127.0.0.1:3000 http://localhost:15021/healthz/ready
   ```

   Пример вывода:
   ```console
   HTTP/1.1 200 OK
   content-type: text/plain
   content-length: 6

   ready
   ```
