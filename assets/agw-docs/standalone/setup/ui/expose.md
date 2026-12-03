## Обзор {#about}

Теперь, когда интерфейс требует входа, предоставьте к нему доступ по HTTPS на собственном имени хоста, чтобы им могли пользоваться вне машины или кластера. Agentgateway завершает TLS на шлюзе, обслуживающем интерфейс, и считывает сертификат и ключ из файловой системы.

Способ обеспечения доступности адреса зависит от метода установки.

* **Kubernetes** предоставляет интерфейсу внешний адрес через Service типа LoadBalancer. Поскольку требования к публикации интерфейса обычно отличаются от требований к трафику прокси, создайте для него отдельный Service вместо добавления порта в основной Service.
* **Бинарный файл или контейнер** не имеют такого механизма: сетевой доступ вы обеспечиваете самостоятельно. В отличие от административного интерфейса, слушатели шлюза привязываются ко всем сетевым интерфейсам, поэтому шлюз UI уже доступен с других хостов, имеющих маршрут к машине. Чтобы открыть к нему более широкий доступ, выполните следующие действия:
   * Запустите agentgateway на хосте с нужным адресом для интерфейса, например на ВМ с публичным IP-адресом.
   * Разрешите порт шлюза в межсетевом экране хоста. В Docker опубликуйте порт с помощью `-p`.
   * Создайте запись DNS, указывающую имя хоста интерфейса на этот хост. Имя должно соответствовать TLS-сертификату и значению `redirectURI` в политике `oidc`.

   Также можно разместить перед хостом собственный обратный прокси или облачный балансировщик нагрузки. В этом случае завершайте TLS на прокси, а не на шлюзе, и пересылайте трафик на порт шлюза.

## Перед началом работы {#before-you-begin}

1. [Разместите интерфейс на отдельном шлюзе]({{< link-hextra path="/documentation/setup/ui/gateway-ui/" >}}). Примеры на этой странице открывают доступ к `ui-gateway` на порту `4001`, созданному в том руководстве.
2. [Защитите интерфейс]({{< link-hextra path="/documentation/setup/ui/secure-ui/" >}}) политикой аутентификации. Добавьте её до открытия доступа, поскольку слушатель шлюза доступен так же, как и остальной трафик прокси.
3. Получите TLS-сертификат и ключ для имени хоста, на котором будет доступен интерфейс, например у DNS-провайдера или в центре сертификации организации.
4. Создайте запись DNS, указывающую это имя хоста на адрес, публикуемый в следующих шагах. Имя должно соответствовать и сертификату, и значению `redirectURI` в политике `oidc`.

## Бинарный файл и Docker {#binary-and-docker}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Сертификат можно добавить к шлюзу UI через интерфейс или в файле конфигурации.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
Возможность сохранения из интерфейса зависит от режима хранения. Подробнее см. [Сохранение изменений из интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).

1. Разместите сертификат и ключ там, где agentgateway сможет их прочитать. Интерфейс сохраняет пути к файлам, а не сами файлы.
   * **Бинарный файл**: это пути на хосте, где работает agentgateway, например `/etc/agentgateway/tls/tls.crt` и `/etc/agentgateway/tls/tls.key`.
   * **Docker**: это пути внутри контейнера. Подключите каталог с сертификатом и ключом, например с помощью `-v "$PWD/tls:/etc/agentgateway/tls:ro"`, и опубликуйте порт шлюза UI через `-p 4001:4001`. Интерфейс не может подключить каталог или опубликовать порт: задайте оба параметра при запуске контейнера. Полная команда приведена на вкладке **Docker** внутри вкладки **Файл конфигурации**.
2. Откройте веб-интерфейс через административный интерфейс, например [http://localhost:15000/ui/traffic/gateways](http://localhost:15000/ui/traffic/gateways) (**Traffic** > **Gateways**). Если вместо этого открыть его через `ui-gateway`, страница перестанет загружаться при переключении шлюза на HTTPS.
3. Для `ui-gateway` нажмите значок **Edit gateway**.
4. Добавьте сертификат на панели **Edit gateway**.
   1. В раскрывающемся списке **Protocol** выберите **HTTPS**.
   2. Раскройте **TLS**.
   3. Укажите `/etc/agentgateway/tls/tls.crt` в поле **Certificate** и `/etc/agentgateway/tls/tls.key` в поле **Key**.

      {{< reuse-image src="img/ui-gateway-tls.png" srcDark="img/ui-gateway-tls-dark.png" alt="Панель Edit gateway для ui-gateway с HTTPS, сертификатом и ключом из /etc/agentgateway/tls" >}}

   4. Нажмите **Save gateway**. У шлюза появятся метки **HTTPS** и **TLS**. Перезапускать agentgateway не требуется.
5. Откройте страницу **Settings** > **UI** и убедитесь, что в списке **Public gateway** указан `ui-gateway`. Если это не так, выберите `ui-gateway` и нажмите **Save UI gateway**.
6. Убедитесь, что шлюз предоставляет ваш сертификат.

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

Другие параметры сертификатов описаны в разделе [Шлюзы]({{< link-hextra path="/documentation/configuration/gateways/" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/standalone/setup/ui/expose-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/standalone/setup/ui/expose-config.md" >}}
{{% /version %}}

## Helm

1. Создайте TLS Secret из сертификата и ключа для имени хоста интерфейса. Сертификат должен быть действителен для имени, для которого вы создали запись DNS.

   ```sh
   kubectl create secret tls agentgateway-ui-tls \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --cert=ui-cert.pem --key=ui-key.pem
   ```

2. Подключите TLS Secret как том и настройте `ui-gateway` для завершения TLS-трафика на шлюзе с сертификатами из этого Secret. Также откройте доступ к интерфейсу через отдельный Service, чтобы интерфейс и трафик прокси не использовали один адрес сервиса. Чарт присваивает дополнительному Service имя `<release name>-<name>`, например `{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}-ui`.

   {{< version exclude-if="1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
   Задайте значение чарта `oidc.enabled: true` для передачи `OIDC_COOKIE_SECRET` из указанного Secret. Одного `oidc.cookieSecretName` недостаточно для передачи ключа, а без него agentgateway не может запуститься с политикой OIDC.
   {{< /version >}}

   ```yaml
   cat <<EOF > values.yaml
   gateway:
     service:
       ports:
       - name: http
         port: 80
         targetPort: 4000
         protocol: TCP
     extraServices:
     - name: ui
       type: LoadBalancer
       ports:
       - name: https
         port: 443
         targetPort: 4001
         protocol: TCP
   config:
     gateways:
       default:
         port: 4000
       ui-gateway:
         port: 4001
         tls:
           cert: /etc/agentgateway/tls/tls.crt
           key: /etc/agentgateway/tls/tls.key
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
   extraVolumes:
   - name: ui-tls
     secret:
       secretName: agentgateway-ui-tls
   extraVolumeMounts:
   - name: ui-tls
     mountPath: /etc/agentgateway/tls
     readOnly: true
   EOF
   ```

   > [!NOTE]
   > Secret типа `kubernetes.io/tls` хранит сертификат как `tls.crt`, а ключ как `tls.key`, поэтому пути `cert` и `key` заканчиваются этими именами файлов. Задание `tls` на шлюзе также переключает его протокол на HTTPS. Другие параметры сертификатов описаны в разделе [Шлюзы]({{< link-hextra path="/documentation/configuration/gateways/" >}}).

3. Обновите релиз с вашим файлом значений.

   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

4. Убедитесь, что под работает.

   ```sh
   kubectl get pods -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     -l app.kubernetes.io/name={{< reuse "agw-docs/standalone/helm-standalone-chart-name.md" >}}
   ```

5. Получите внешний адрес Service интерфейса, например `34.xx.xxx.xx` в следующем примере.

   {{< reuse "agw-docs/snippets/kind-loadbalancer-tip.md" >}}

   ```sh
   kubectl get svc {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}-ui \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

   Пример вывода:

   ```txt
   NAME                         TYPE           CLUSTER-IP     EXTERNAL-IP    PORT(S)         AGE
   {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}-ui   LoadBalancer   10.xx.xxx.xx   34.xx.xxx.xx   443:31820/TCP   30s
   ```

6. У DNS-провайдера направьте имя хоста интерфейса, например `agentgateway.example.com`, на внешний адрес.

7. Убедитесь, что шлюз предоставляет ваш сертификат.

   ```sh
   echo | openssl s_client -connect agentgateway.example.com:443 \
     -servername agentgateway.example.com 2>/dev/null | openssl x509 -noout -subject -dates
   ```

   Пример вывода:

   ```txt
   subject=CN=agentgateway.example.com
   notBefore=Aug 20 14:34:40 2026 GMT
   notAfter=Sep 19 14:34:40 2026 GMT
   ```

8. Убедитесь, что HTTPS-запросы перенаправляются к вашему IdP.

   ```sh
   curl -s -o /dev/null -D- https://agentgateway.example.com/ui | grep -i location
   ```

   Пример вывода:

   ```
   location: https://keycloak.example.com/realms/agentgateway/protocol/openid-connect/auth?response_type=code&client_id=agentgateway-ui&...
   ```

## Вход в интерфейс {#log-in-to-the-ui}

Процесс входа одинаков при любом способе установки, поскольку политика `oidc` относится к шлюзу, а не к установке. Используйте имя хоста интерфейса, если он опубликован на нём, либо локальный адрес шлюза, если вы ещё тестируете на собственной машине.

1. Откройте в браузере интерфейс на вашем имени хоста, например `https://agentgateway.example.com/ui`. При локальном запуске исполняемого файла или Docker используйте адрес шлюза, например `http://localhost:4001/ui`.
2. Убедитесь, что agentgateway перенаправляет вас к IdP для входа.
3. Войдите под пользователем из вашего IdP.
4. Убедитесь, что IdP возвращает вас в интерфейс и открывается страница **Gateway Overview**. На ней перечислены доступные возможности LLM, MCP и Traffic.

   {{< reuse-image src="img/agentgateway-ui-landing.png" srcDark="img/agentgateway-ui-landing-dark.png" >}}

Дальнейшие возможности описаны в разделе [Запуск интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}).

О сохранении изменений конфигурации через интерфейс см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}). В режиме хранения только для чтения, используемом Helm-чартом по умолчанию, интерфейс показывает действующую конфигурацию, но сохранение завершается ошибкой: чарт подключает файл конфигурации только для чтения.

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" %}}
## Доступ через прокси, удаляющий префикс пути {#path-prefix}

Если обратный прокси или облачный балансировщик публикует веб-интерфейс с префиксом пути и удаляет его перед пересылкой запроса, задайте публичный префикс в `ui.basePath`. Слушатель шлюза по-прежнему принимает и обслуживает пути `/ui` и `/api`. Браузер получает значение `ui.basePath` в ссылках, путях к ресурсам, вызовах API и перенаправлениях при входе.

Значение `ui.basePath` применяется к веб-интерфейсу, который обслуживает шлюз. На административном порту веб-интерфейс остаётся доступен по пути `/ui/`, например `http://localhost:15000/ui/`.

Например, пользователи открывают `https://agentgateway.example.com/team/agentgateway/ui/`, а прокси пересылает запрос на шлюз веб-интерфейса по пути `/ui/`. В этом случае задайте `ui.basePath` равным `/team/agentgateway`.

```yaml
ui:
  basePath: /team/agentgateway
  gateways: [ui-gateway]
```

В файле значений Helm раздел `ui` находится в разделе `config`, как описано в инструкции для [Helm](#helm).

Значение `ui.basePath` должно удовлетворять следующим требованиям. В противном случае agentgateway отклоняет конфигурацию с ошибкой `invalid ui.basePath`.
* Значение начинается с `/`, например `/agentgateway`.
* Значение не заканчивается на `/`. Одиночный символ `/` недопустим.
* Значение не содержит `//`.
* Допустимы только буквы и цифры ASCII и символы `/`, `-`, `.`, `_`, `~` и `%`.

Если веб-интерфейс защищён OIDC, добавьте тот же префикс в URI перенаправления и зарегистрируйте URI у провайдера удостоверений. Например, выполняя шаги из раздела [Защита веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/secure-ui/" >}}), задайте `REDIRECT_URI` равным `https://agentgateway.example.com/team/agentgateway/oauth/callback`. Agentgateway удаляет префикс из пути обратного вызова, поэтому путь совпадает и после удаления префикса прокси.

В следующем примере показано, где задать `basePath`, если веб-интерфейс использует политику `oidc`. Добавьте `basePath` в раздел `ui` с политикой `oidc` из раздела [Защита веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/secure-ui/" >}}). Сохраните значения эмитента, клиента и областей действия из этого руководства. Примените изменение тем же способом, что и политику `oidc`.

```yaml
ui:
  basePath: /team/agentgateway
  gateways: [ui-gateway]
  policies:
    oidc:
      issuer: https://idp.example.com/realms/agentgateway
      clientId: agentgateway-ui
      clientSecret: $UI_CLIENT_SECRET
      redirectURI: https://agentgateway.example.com/team/agentgateway/oauth/callback
      scopes:
      - profile
      - email
```

После настройки прокси откройте общедоступный URL веб-интерфейса, например `https://agentgateway.example.com/team/agentgateway/ui/`. Прямые ссылки, перезагрузка страниц, ресурсы, вызовы API и вход через OIDC используют общедоступный префикс.
{{% /version %}}

## Очистка {#cleanup}

{{< reuse "agw-docs/snippets/cleanup.md" >}}

{{< tabs >}}
{{% tab name="Бинарный файл и Docker" %}}
1. Удалите разделы `tls` и `ui.policies` из файла конфигурации, а также `ui-gateway`, если отдельный порт интерфейса больше не нужен.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 4000
   ui:
     gateways: default
   ```

2. Перезапустите agentgateway с обновлённой конфигурацией.

3. Удалите запись DNS для имени хоста интерфейса и клиент интерфейса из вашего IdP.
{{% /tab %}}
{{% tab name="Helm" %}}
1. Оставьте веб-интерфейс доступным только через административный интерфейс и удалите дополнительный Service.

   ```yaml
   cat <<'EOF' > values.yaml
   config:
     gateways:
       default:
         port: 4000
     routes:
     - matches:
       - path:
           pathPrefix: /
       backends:
       - host: httpbin.httpbin.svc.cluster.local:8000
   EOF
   ```

2. Обновите релиз с вашим файлом значений.

   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

3. Удалите созданные Secret.

   ```sh
   kubectl delete secret agentgateway-ui-secrets agentgateway-ui-tls \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

4. Удалите запись DNS для имени хоста интерфейса и клиент интерфейса из вашего IdP.
{{% /tab %}}
{{< /tabs >}}

## Следующие шаги {#next-steps}

* [Выберите место хранения конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}), чтобы интерфейс мог сохранять изменения.
* [Обновите конфигурацию]({{< link-hextra path="/documentation/setup/update/" >}}), отредактировав файл напрямую.
