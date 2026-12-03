---
title: Слушатели
weight: 25
description: "Задайте порты, протоколы и параметры TLS, с которыми agentgateway принимает входящий трафик."
---

Слушатели — точки входа трафика в agentgateway.
Agentgateway поддерживает трафик {{< gloss "HTTP (Hypertext Transfer Protocol)" >}}HTTP{{< /gloss >}} и {{< gloss "TCP (Transmission Control Protocol)" >}}TCP{{< /gloss >}} с {{< gloss "TLS (Transport Layer Security)" >}}TLS{{< /gloss >}} и без него.

Слушатель настраивается как часть шлюза. Шлюз с одним слушателем задаёт протокол и TLS напрямую. Для нескольких имён хостов на одном порту шлюз определяет каждый слушатель в поле `listeners`. Подробнее о шлюзах и подключении маршрутов см. [Шлюзы]({{< link-hextra path="/documentation/configuration/gateways/" >}}).

## Слушатели HTTP {#http-listeners}

Для настройки HTTP-слушателя задайте `protocol: HTTP` на шлюзе.
Этот протокол также используется по умолчанию, если протокол не указан.

HTTP-слушатель можно добавить через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Чтобы добавить шлюз с HTTP-слушателем в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия. Они создают тот же шлюз `http`, что и пример на вкладке **Файл конфигурации**.

1. Откройте **Traffic** > **Gateways** и нажмите **Add gateway**.
2. Введите `http` в **Name** и `3000` в **Port**.
3. Оставьте **HTTP** в **Protocol**.

   {{< reuse-image src="img/ui-listeners-http.png" srcDark="img/ui-listeners-http-dark.png" alt="Панель добавления шлюза http на порту 3000 с протоколом HTTP" >}}

4. Нажмите **Save gateway**.

HTTP используется по умолчанию, поэтому веб-интерфейс не записывает поле `protocol` в запись шлюза.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
Например:
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  http:
    port: 3000
    protocol: HTTP
routes: []
```
{{% /tab %}}
{{< /tabs >}}

## Слушатели HTTPS {#https-listeners}

Для обслуживания {{< gloss "HTTPS (HTTP Secure)" >}}HTTPS{{< /gloss >}} нужны сертификаты TLS и `protocol: HTTPS` на шлюзе. При заданном `tls` протокол по умолчанию — `HTTPS`, поэтому поле `protocol` можно не указывать.

{{< tabs >}}
{{% tab name="UI" %}}
Следующие действия создают тот же шлюз `https`, что и пример на вкладке **Файл конфигурации**.

1. Откройте **Traffic** > **Gateways** и нажмите **Add gateway**.
2. Введите `https` в **Name** и `443` в **Port**.
3. Выберите **HTTPS** в **Protocol**.
4. Разверните раздел **TLS** и введите пути к файлам.
   * **Certificate**: `examples/tls/certs/cert.pem`
   * **Key**: `examples/tls/certs/key.pem`

   {{< reuse-image src="img/ui-listeners-https.png" srcDark="img/ui-listeners-https-dark.png" alt="Панель добавления шлюза https на порту 443 с протоколом HTTPS, сертификатом и ключом из examples/tls/certs" >}}

5. Нажмите **Save gateway**.

Файлы сертификата и ключа должны существовать при сохранении. Относительные пути отсчитываются от рабочего каталога agentgateway. Веб-интерфейс не записывает `protocol: HTTPS`: он подразумевается при заданном `tls`.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  https:
    port: 443
    protocol: HTTPS
    tls:
      cert: examples/tls/certs/cert.pem
      key: examples/tls/certs/key.pem
routes: []
```
{{% /tab %}}
{{< /tabs >}}

Для создания самоподписанного сертификата для локальных проверок используйте `openssl`. Такие сертификаты вызывают предупреждения безопасности в браузерах и клиентах. В промышленной среде используйте сертификат доверенного центра сертификации, например Let's Encrypt.

```sh
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=localhost"
```

По умолчанию слушатель принимает любой трафик на порту.
Для нескольких имён хостов на одном порту добавьте именованный слушатель для каждого в поле `listeners` шлюза и задайте `hostname`. Трафик маршрутизируется по [имени хоста](https://en.wikipedia.org/wiki/Server_Name_Indication).
Используются наиболее точное совпадение и соответствующие сертификаты TLS.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Traffic** > **Gateways** и нажмите **Add gateway**.
2. Задайте **Name** и **Port**, например `web` и `443`.
3. Выберите **Multiple listeners** и нажмите **Save gateway**. У шлюза появится один слушатель `listener1`.

   > [!NOTE]
   > Выберите **Multiple listeners** до изменения остальных полей. Этот вариант недоступен после выбора HTTPS или TLS либо добавления политики к шлюзу.

4. В таблице слушателей шлюза `web` нажмите **Edit listener** у `listener1` и заполните панель **Edit listener**.
   1. Введите `discrete` в **Name**.
   2. Выберите **HTTPS** в **Protocol**.
   3. Введите `a.example.com` в **Hostname**.
   4. Разверните **TLS**. Введите `examples/tls/certs/cert-a.pem` в **Certificate** и `examples/tls/certs/key-a.pem` в **Key**.

   {{< reuse-image src="img/ui-listeners-hostname.png" srcDark="img/ui-listeners-hostname-dark.png" alt="Панель редактирования listener1 на шлюзе web: слушатель HTTPS для a.example.com с сертификатом cert-a.pem и ключом key-a.pem" >}}

5. Нажмите **Save listener**.
6. В заголовке шлюза `web` нажмите значок **Add listener**. В панели **Add listener** создайте `wildcard` так же, как `discrete`.
   1. Введите `wildcard` в **Name**.
   2. Выберите **HTTPS** в **Protocol**.
   3. Введите `*.example.com` в **Hostname**.
   4. Разверните **TLS**. Введите `examples/tls/certs/cert-wildcard.pem` в **Certificate** и `examples/tls/certs/key-wildcard.pem` в **Key**.
   5. Нажмите **Save listener**.

Веб-интерфейс не записывает `protocol: HTTPS` в слушателях: он подразумевается при заданном `tls`.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  web:
    port: 443
    listeners:
    - name: discrete
      protocol: HTTPS
      hostname: a.example.com
      tls:
        cert: examples/tls/certs/cert-a.pem
        key: examples/tls/certs/key-a.pem
    - name: wildcard
      protocol: HTTPS
      hostname: "*.example.com"
      tls:
        cert: examples/tls/certs/cert-wildcard.pem
        key: examples/tls/certs/key-wildcard.pem
routes: []
```
{{% /tab %}}
{{< /tabs >}}

Для подключения маршрута к одному слушателю вместо всего шлюза укажите `web/discrete` или `web/wildcard` в поле `gateways` маршрута.

### Обязательные клиентские сертификаты {#mtls}

Чтобы требовать сертификат клиента, то есть использовать взаимную аутентификацию TLS (mTLS), задайте поле `root` в разделе `tls` слушателя. Файл `root` содержит сертификат центра сертификации (CA), подписывающего сертификаты клиентов. Без сертификата от этого центра согласование TLS завершается ошибкой и клиент не получает HTTP-ответ.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  https:
    port: 3443
    tls:
      cert: ./certs/server.pem
      key: ./certs/server.key
      root: ./certs/ca.pem
routes: []
```

Для отправки запроса с клиентским сертификатом передайте клиенту сертификат и его ключ. Например, в `curl` используйте параметры `--cert` и `--key`.

```sh
curl --cacert ./certs/ca.pem --cert ./certs/client.pem --key ./certs/client.key https://localhost:3443/
```

### Ограничение версий TLS и наборов шифров {#tls-versions}

По умолчанию слушатель HTTPS принимает подключения TLS 1.2 и TLS 1.3 со всеми наборами шифров по умолчанию. Чтобы ограничить настройки отдельного слушателя, задайте `minTLSVersion`, `maxTLSVersion` и `cipherSuites` в его разделе `tls`. В следующем примере разрешены только подключения TLS 1.3 с набором шифров `TLS_AES_256_GCM_SHA384`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  https:
    port: 3443
    tls:
      cert: ./certs/server.pem
      key: ./certs/server.key
      minTLSVersion: TLS_V1_3
      cipherSuites:
      - TLS_AES_256_GCM_SHA384
routes: []
```

| Поле | Описание |
| --- | --- |
| `minTLSVersion` | Минимальная принимаемая слушателем версия TLS, `TLS_V1_2` или `TLS_V1_3`. Agentgateway поддерживает только TLS 1.2 и TLS 1.3. Схема конфигурации также содержит `TLS_V1_0` и `TLS_V1_1`, поэтому редактор принимает их. Однако agentgateway при загрузке файла отклоняет слушатель с любым из этих значений, выдавая ошибку `unsupported TLS version`. |
| `maxTLSVersion` | Максимальная принимаемая слушателем версия TLS, `TLS_V1_2` или `TLS_V1_3`. Если `minTLSVersion` выше `maxTLSVersion`, agentgateway отклоняет слушатель с ошибкой `invalid TLS version range`. |
| `cipherSuites` | Разрешённые наборы шифров. Для TLS 1.3 допустимы `TLS_AES_256_GCM_SHA384`, `TLS_AES_128_GCM_SHA256` и `TLS_CHACHA20_POLY1305_SHA256`. Для TLS 1.2 допустимы `TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384`, `TLS_ECDHE_ECDSA_WITH_AES_128_GCM_SHA256`, `TLS_ECDHE_ECDSA_WITH_CHACHA20_POLY1305_SHA256`, `TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384`, `TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256` и `TLS_ECDHE_RSA_WITH_CHACHA20_POLY1305_SHA256`. Если в списке только наборы TLS 1.3, подключения всех клиентов TLS 1.2 блокируются. |
| `keyExchangeGroups` | Разрешённые слушателем группы обмена ключами при согласовании TLS. Допустимые значения: `X25519`, `P-256`, `P-384` и `X25519_MLKEM768`. Если поле не задано, agentgateway использует группы по умолчанию. |

Если клиент не соответствует этим ограничениям, согласование TLS завершается ошибкой. Например, клиент TLS 1.2 получает предупреждение `protocol version`, а клиент TLS 1.3, предлагающий только `TLS_AES_128_GCM_SHA256`, — предупреждение `handshake failure`.

### Перенаправление HTTP на HTTPS {#redirect-http-to-https}

Слушатели одного шлюза используют общий порт, поэтому не могут смешивать зашифрованный и открытый трафик. Для одновременного обслуживания HTTP и HTTPS задайте отдельные шлюзы и подключите маршрут с `requestRedirect` к HTTP-шлюзу. Следующий пример принимает открытый HTTP на порту 80 и перенаправляет его на HTTPS, обслуживая зашифрованный трафик на порту 443.

```yaml
gateways:
  http:
    port: 80
    protocol: HTTP
  https:
    port: 443
    protocol: HTTPS
    tls:
      cert: ./certs/cert.pem
      key: ./certs/key.pem
routes:
- name: redirect
  gateways: [http]  # Redirects plaintext traffic to the https gateway
  policies:
    requestRedirect:
      scheme: https
```

## Слушатели TCP {#tcp-listeners}

Для настройки TCP-слушателя задайте `protocol: TCP` на шлюзе.
TCP-слушатели подходят для трафика, не использующего HTTP.

> [!NOTE]
> Многие функции agentgateway предназначены для HTTP и недоступны для трафика TCP.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Traffic** > **Gateways** и нажмите **Add gateway**.
2. Задайте **Name** и **Port**, например `tcp` и `9000`.
3. Выберите **TCP** в **Protocol**.

   {{< reuse-image src="img/ui-listeners-tcp.png" srcDark="img/ui-listeners-tcp-dark.png" alt="Панель добавления шлюза tcp на порту 9000 с протоколом TCP" >}}

4. Нажмите **Save gateway**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  tcp:
    port: 9000
    protocol: TCP
tcpRoutes: []
```
{{% /tab %}}
{{< /tabs >}}

Обратите внимание: пример использует `tcpRoutes` вместо `routes`, предназначенного для HTTP-маршрутов.

## Слушатели TLS {#tls-listeners}

Для обслуживания TLS задайте `protocol: TLS`.

> [!NOTE]
> Для HTTP-трафика, зашифрованного TLS, используйте [слушатели HTTPS](#https-listeners).

Слушатели TLS могут _завершать_ TLS или _пропускать_ его без изменений.
Ни TCP-слушатель, ни слушатель TLS со сквозной передачей не завершают TLS. Однако последний позволяет маршрутизировать по имени хоста через [SNI](https://en.wikipedia.org/wiki/Server_Name_Indication).

{{< tabs >}}
{{% tab name="UI" %}}
TLS-слушатель без сертификата пропускает TLS без изменений. С сертификатом и ключом он завершает TLS.

1. Откройте **Traffic** > **Gateways** и нажмите **Add gateway**.
2. Задайте **Name** и **Port**, например `tls` и `8443`.
3. Выберите **Multiple listeners** и нажмите **Save gateway**. У шлюза появится один слушатель `listener1`.
4. В таблице слушателей шлюза `tls` нажмите **Edit listener** у `listener1` и добавьте слушатель со сквозной передачей.
   1. Введите `passthrough` в **Name**.
   2. Выберите **TLS** в **Protocol**.
   3. Введите `passthrough.example.com` в **Hostname**.
   4. Оставьте раздел **TLS** пустым.
5. Нажмите **Save listener**.
6. В заголовке шлюза `tls` нажмите **Add listener** и добавьте слушатель с завершением TLS.
   1. Введите `termination` в **Name**.
   2. Выберите **TLS** в **Protocol**.
   3. Введите `termination.example.com` в **Hostname**.
   4. Разверните **TLS**. Введите `examples/tls/certs/cert.pem` в **Certificate** и `examples/tls/certs/key.pem` в **Key**.

   {{< reuse-image src="img/ui-listeners-tls.png" srcDark="img/ui-listeners-tls-dark.png" alt="Панель добавления слушателя шлюза tls с завершением TLS для termination.example.com, сертификатом cert.pem и ключом key.pem" >}}

7. Нажмите **Save listener**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  tls:
    port: 8443
    listeners:
    - name: passthrough
      hostname: passthrough.example.com
      protocol: TLS
    - name: termination
      hostname: termination.example.com
      protocol: TLS
      tls:
        cert: examples/tls/certs/cert.pem
        key: examples/tls/certs/key.pem
tcpRoutes: []
```
{{% /tab %}}
{{< /tabs >}}
