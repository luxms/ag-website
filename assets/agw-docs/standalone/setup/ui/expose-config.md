1. Добавьте раздел `tls` в шлюз, к которому подключён веб-интерфейс. Agentgateway читает сертификат и ключ из файловой системы. Настройка `tls` также переключает протокол шлюза на HTTPS. Используйте сертификат для имени хоста, для которого вы создали запись DNS.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 4000
     ui-gateway:
       port: 4001
       tls:
         cert: /etc/agentgateway/tls/tls.crt
         key: /etc/agentgateway/tls/tls.key
   ```

2. Запустите agentgateway с обновлённой конфигурацией.

   {{< tabs >}}
   {{% tab name="Исполняемый файл" %}}
   Пути `cert` и `key` относятся к хосту, где работает agentgateway. Разместите файлы по этим путям или укажите в конфигурации их фактическое расположение. Монтирование не требуется.

   ```sh
   agentgateway -f config.yaml
   ```
   {{% /tab %}}
   {{% tab name="Docker" %}}
   Пути `cert` и `key` находятся внутри контейнера, поэтому смонтируйте каталог с сертификатом и ключом по родительскому пути. Следующий пример монтирует локальный каталог `tls` с файлами `tls.crt` и `tls.key` в `/etc/agentgateway/tls`.

   ```sh
   docker run -d \
     --name agentgateway \
     --user "$(id -u):$(id -g)" \
     -v "$PWD/config.yaml:/config.yaml" \
     -v "$PWD/tls:/etc/agentgateway/tls:ro" \
     -p 4000:4000 -p 4001:4001 \
     -e OIDC_COOKIE_SECRET \
     -e ISSUER_URL -e UI_CLIENT_ID -e UI_CLIENT_SECRET -e REDIRECT_URI \
     {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}} \
     -f /config.yaml
   ```
   {{% /tab %}}
   {{< /tabs >}}

3. Убедитесь, что шлюз предоставляет ваш сертификат.

   ```sh
   echo | openssl s_client -connect agentgateway.example.com:4001 \
     -servername agentgateway.example.com 2>/dev/null | openssl x509 -noout -subject -dates
   ```

   Пример вывода:

   ```txt
   subject=CN=agentgateway.example.com
   notBefore=Aug 24 17:20:56 2026 GMT
   notAfter=Sep 23 17:20:56 2026 GMT
   ```

Другие настройки сертификатов см. в разделе [Шлюзы]({{< link-hextra path="/documentation/configuration/gateways/" >}}).
