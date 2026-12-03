Шаги зависят от способа установки: каждый из них доставляет файл конфигурации прокси по-разному.

## Обзор {#about}

В автономном режиме единственным источником конфигурации прокси служит один файл. Agentgateway отслеживает его и перезагружает при изменении содержимого, поэтому большинство изменений вступает в силу без перезапуска процесса.{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}} Agentgateway также отслеживает файлы секретов, на которые ссылается конфигурация, например файл `params.apiKey`, `basicAuth.htpasswd`, `backendAuth.gcp.credential` или файл секрета либо ключа подписи OAuth `clientAuth`, и перезагружает конфигурацию при их изменении.{{< /version >}}

```txt
INFO state_manager  Watching config file: /config/config.yaml
INFO state_manager  loaded config from File("/config/config.yaml")
```

Перед редактированием учитывайте два момента.

* **Не все поля перезагружаются.** Раздел верхнего уровня `config` содержит параметры запуска, например `adminAddr`, `storage`, `database`, `logging` и `tracing`. Agentgateway применяет их только при запуске процесса, кроме `config.modelCatalog`{{< version exclude-if="1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}} и `config.standardAttributes`{{< /version >}}, которые перезагружаются динамически. Остальные поля, включая `gateways`, `routes`, `llm`, `mcp` и `ui`, перезагружаются без перезапуска. Подробнее см. [Поля, требующие перезапуска](#restart-required).
* **Интерфейс может записывать изменения в этот файл.** В режиме хранения по умолчанию при запуске исполняемого файла или Docker agentgateway записывает управляемые через интерфейс ресурсы обратно в тот же файл. Он служит не только входом, но и выходом. О режиме только для чтения и сохранении изменений интерфейса в базе данных см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
Чтобы проверить применение изменения, прочитайте поле `configReload` конечной точки `/api/runtime`. Не используйте для этого `/api/config/effective`: она читает файл с диска, а в режиме хранения `hybrid` объединяет его с ресурсами базы данных, поэтому показывает изменение даже при его отклонении agentgateway. Чтобы увидеть действующую конфигурацию, включая параметры запуска из раздела `config`, используйте `/config_dump` на административном адресе. Подробнее см. [Просмотр конфигурации agentgateway]({{< link-hextra path="/documentation/operations/inspect-config/" >}}).
{{< /version >}}

### Поля, требующие перезапуска {#restart-required}

Раздел верхнего уровня `config` читается при запуске. Если изменить его поле, agentgateway перезагрузит файл, но продолжит работать с прежним значением до перезапуска процесса. Например, задание `config.storage.mode` работающему экземпляру не меняет режим хранения до перезапуска. Agentgateway динамически перезагружает `config.modelCatalog`, поэтому изменение каталога не требует перезапуска.{{< version exclude-if="1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}} Параметр `config.standardAttributes` также перезагружается динамически. Изменения стандартных атрибутов пользователя и группы для журналов запросов вступают в силу без перезапуска процесса.{{< /version >}}

Шаги для каждого способа установки включают соответствующую команду перезапуска.

### Проверка файла перед применением {#check-a-file-before-you-apply-it}

В любой момент можно проверить файл конфигурации на ошибки без запуска прокси. Это полезно перед изменением работающего экземпляра и перед включением файла в файл значений Helm.

```sh
agentgateway --validate-only -f config.yaml
```

### Ошибка при изменении конфигурации {#invalid-change}

Если новый файл не загружается из-за синтаксической ошибки или неизвестного поля, agentgateway отклоняет изменение целиком. Шлюз продолжает обслуживать запросы с предыдущей конфигурацией и записывает причину в журнал в сообщении `Failed to reload config`.

```txt
ERROR state_manager  Failed to reload config: ...
```

Agentgateway также отражает результат в метрике `agentgateway_config_synchronized`, которую публикует на порту метрик. По умолчанию это порт `15020`. После отклонённой перезагрузки значение метрики равно `0`, после следующей успешной — `1`. Для контейнера Docker или пода Kubernetes сначала опубликуйте порт метрик или настройте его проброс.

```sh
curl -s http://localhost:15020/metrics | grep ^agentgateway_config_synchronized
```

Исправьте ошибку и примените файл тем же способом, что и при первоначальном изменении.

Если порт шлюза занят другим процессом, поведение зависит от момента применения конфигурации.

* **При запуске** agentgateway завершает работу с ошибкой `failed to start bind listener(s)`, в которой указан порт. Освободите порт или измените порт шлюза и снова запустите agentgateway.
* **При перезагрузке конфигурации** добавление шлюза на занятом порту вызывает ту же ошибку в сообщении `Failed to reload config`, а значение метрики становится `0`. Остальные изменения применяются. Порт остаётся закрытым, даже если его освободить и повторно сохранить файл, хотя метрика возвращается к `1`. Чтобы открыть порт, перезапустите agentgateway.

## Бинарный файл {#binary}

Отредактируйте файл, переданный `agentgateway -f`, либо сгенерированный файл в каталоге пользовательской конфигурации, если agentgateway запущен без аргументов.

1. Найдите файл, загруженный работающим процессом. Agentgateway записывает путь при запуске.

   ```txt
   INFO state_manager  loaded config from File("/home/example/.config/agentgateway/config.yaml")
   ```

2. Откройте файл в редакторе. Следующий пример добавляет маршрут к шлюзу `default`.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 4000
   routes:
   - matches:
     - path:
         pathPrefix: /
     backends:
     - host: httpbin.org:80
   ```

3. Сохраните файл. Agentgateway перечитает его и запишет результат перезагрузки в журнал. При ошибке в файле в журнале появится сообщение `Failed to reload config`, а прежняя конфигурация сохранится. Подробнее см. раздел [Ошибка при изменении конфигурации](#invalid-change).

   ```txt
   INFO state_manager  loaded config from File("/home/example/.config/agentgateway/config.yaml")
   ```

4. **Необязательно**: если вы изменили [поле, применяемое только при запуске](#restart-required), в разделе верхнего уровня `config`, перезапустите процесс. Остановите его, например сочетанием `ctrl+c`, и запустите снова.

   ```sh
   agentgateway -f config.yaml
   ```

{{% version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
5. Убедитесь, что действующая конфигурация включает изменение. Agentgateway предоставляет загруженную конфигурацию через административный API, поэтому проверка также показывает ресурсы, добавляемые слоем базы данных в режиме хранения `hybrid`.

   ```sh
   curl -s http://localhost:15000/api/config/effective | jq
   ```

   Пример вывода:

   ```json
   {
     "config": {
       "storage": {
         "mode": "file"
       }
     },
     "gateways": {
       "default": {
         "port": 4000
       }
     },
     "llm": {
       "models": []
     },
     "mcp": {
       "targets": []
     },
     "ui": {}
   }
   ```

   > [!NOTE]
   > Этот API вызывает сам интерфейс, поэтому он доступен везде, где доступен интерфейс: по умолчанию через административный интерфейс на `localhost:15000` и на порту каждого шлюза из раздела `ui`. Он отличается от отладочных конечных точек административного интерфейса, например `/config_dump`, доступных только на административном адресе. Подробнее см. [Веб-интерфейс и административный интерфейс — разные вещи]({{< link-hextra path="/documentation/setup/ui/#admin-interface" >}}).
{{% /version %}}
{{% version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
5. Убедитесь, что agentgateway применил изменение. Поле `configReload` конечной точки `/api/runtime` сообщает об успехе последней перезагрузки.

   ```sh
   curl -s http://localhost:15000/api/runtime | jq .configReload
   ```

   Пример вывода:

   ```json
   {
     "synchronized": true,
     "lastError": null
   }
   ```

   Если agentgateway отклоняет файл, он продолжает обслуживать запросы с прежней конфигурацией. Поле `synchronized` равно `false`, а `lastError` содержит причину. Исправьте ошибку и снова сохраните файл.

   ```json
   {
     "synchronized": false,
     "lastError": "gateways.default: unknown field `bogusField` at line 10 column 5"
   }
   ```

   > [!NOTE]
   > Конечная точка `/api/runtime` доступна везде, где доступен интерфейс: по умолчанию через административный интерфейс на `localhost:15000` и на порту каждого шлюза из раздела `ui`.
{{% /version %}}

## Docker {#docker}

Контейнер читает конфигурацию по подключённому пути, поэтому вы редактируете файл на хосте, а контейнер подхватывает изменения.

1. Отредактируйте файл в подключённом каталоге или по подключённому пути. Если каталог подключён к `/config`, внутри него используется файл `config.yaml`.

   ```sh
   vi agentgateway-config/config.yaml
   ```

2. Сохраните файл. Agentgateway перезагрузит его внутри контейнера. Проверьте журналы контейнера для подтверждения.

   ```sh
   docker logs <container-name> | tail -5
   ```

   Пример вывода:

   ```txt
   INFO state_manager  loaded config from File("/config/config.yaml")
   ```

3. **Необязательно**: если конфигурация подключена только для чтения или изменено [поле, применяемое только при запуске](#restart-required), в разделе верхнего уровня `config`, перезапустите контейнер.

   ```sh
   docker restart <container-name>
   ```

{{% version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
4. Убедитесь, что действующая конфигурация включает изменение. Обращайтесь к административному API через опубликованный порт шлюза, например 4000 в сгенерированной конфигурации: административный адрес привязан к loopback-интерфейсу самого контейнера и недоступен с хоста. Подробнее см. [Доступ к интерфейсу в контейнере]({{< link-hextra path="/documentation/operations/debug/#docker-admin-addr" >}}).

   ```sh
   curl -s http://localhost:4000/api/config/effective | jq
   ```
{{% /version %}}
{{% version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
4. Убедитесь, что agentgateway применил изменение. Обращайтесь к административному API через опубликованный порт шлюза, например 4000 в сгенерированной конфигурации: административный адрес привязан к loopback-интерфейсу самого контейнера и недоступен с хоста. Подробнее см. [Доступ к интерфейсу в контейнере]({{< link-hextra path="/documentation/operations/debug/#docker-admin-addr" >}}).

   ```sh
   curl -s http://localhost:4000/api/runtime | jq .configReload
   ```

   Пример вывода:

   ```json
   {
     "synchronized": true,
     "lastError": null
   }
   ```

   Если `synchronized` равно `false`, agentgateway отклонил файл и сохранил прежнюю конфигурацию. Поле `lastError` содержит причину.
{{% /version %}}

## Helm {#helm}

При использовании Helm-чарта файл на прокси не редактируется напрямую. Значение Helm `config` содержит весь файл конфигурации agentgateway, а чарт записывает его в ConfigMap, подключённый к поду. Для изменения конфигурации измените значения и обновите релиз.

{{< version exclude-if="1.5.x" >}}
Перезапуск подов при обновлении зависит от изменённых параметров. Чарт хеширует только параметры, читаемые agentgateway при запуске: собственный вложенный раздел `config` agentgateway, кроме `config.modelCatalog`. Изменение такого параметра меняет хеш и запускает последовательное обновление подов. Остальные изменения, например `gateways`, `routes`, `llm`, `mcp`, `ui` или `config.modelCatalog`, попадают в работающие поды через подключённый ConfigMap и перезагружаются agentgateway без перезапуска. Разделение полей описано в разделе [Поля, требующие перезапуска](#restart-required).

> [!WARNING]
> По умолчанию число реплик Deployment agentgateway равно `1`. Чтобы избежать краткого прерывания трафика при изменении, вызывающем обновление подов, увеличьте `replicaCount` до значения больше `1`. Тогда один из подов сможет продолжать обслуживать трафик, пока развёртывается новая конфигурация.
{{< /version >}}
{{< version include-if="1.5.x" >}}
> [!WARNING]
> По умолчанию число реплик Deployment agentgateway равно `1`. Чтобы избежать краткого прерывания трафика при обновлении, увеличьте `replicaCount` до значения больше `1`. Тогда один из подов сможет продолжать обслуживать трафик, пока развёртывается новая конфигурация.
{{< /version >}}

1. Создайте или отредактируйте файл значений Helm, например `values.yaml`. Собственные поля верхнего уровня agentgateway включают раздел, также называемый `config`. Он оказывается вложенным в значение Helm `config`. Доступные настройки agentgateway приведены в схеме и интерактивном инструменте просмотра в [справочнике конфигурации]({{< link-hextra path="/reference/configuration/" >}}).

   ```yaml
   cat <<'EOF' > values.yaml
   config:                    # Helm value: the whole agentgateway configuration file
     gateways:                # agentgateway field
       default:
         port: 4000
     routes:
     - matches:
       - path:
           pathPrefix: /
       backends:
       - host: httpbin.httpbin.svc.cluster.local:8000
     config:                  # agentgateway field: agentgateway's own 'config' section
       logging:
         level: info
   replicaCount: 2            # run multiple replicas of the agentgateway proxy
   EOF
   ```

2. Передайте файл Helm при обновлении.

   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

3. Убедитесь, что ConfigMap содержит изменение.

   ```sh
   kubectl get configmap {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}-config \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}} -o jsonpath='{.data.config\.yaml}'
   ```

4. **Необязательно**: чтобы перезапустить поды без изменения конфигурации, например для подхвата изменения подключённого Secret, выполните последовательный перезапуск Deployment.{{< version include-if="1.5.x" >}} Обновление Helm на предыдущем шаге уже перезапускает поды при изменении ConfigMap.{{< /version >}}{{< version exclude-if="1.5.x" >}} Обновление Helm на предыдущем шаге самостоятельно обновляет поды только при изменении параметра, читаемого agentgateway при запуске.{{< /version >}}

   ```sh
   kubectl rollout restart deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

{{% version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
5. Убедитесь, что действующая конфигурация включает изменение.

   1. Настройте перенаправление административного порта.

      ```sh
      kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
        deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 15000:15000
      ```

   2. Проверьте данные административного API. В режиме хранения `hybrid` проверка показывает базовую конфигурацию ConfigMap, объединённую с ресурсами, сохранёнными интерфейсом в базе данных.

      ```sh
      curl -s http://localhost:15000/api/config/effective | jq
      ```
{{% /version %}}
{{% version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
5. Убедитесь, что agentgateway применил изменение.

   1. Настройте перенаправление административного порта.

      ```sh
      kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
        deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 15000:15000
      ```

   2. Проверьте успех последней перезагрузки. Доставка изменения ConfigMap в под может занять минуту.

      ```sh
      curl -s http://localhost:15000/api/runtime | jq .configReload
      ```

      Пример вывода:

      ```json
      {
        "synchronized": true,
        "lastError": null
      }
      ```

      Если `synchronized` равно `false`, agentgateway отклонил конфигурацию и сохранил прежнюю. Поле `lastError` содержит причину.

   3. Необязательно: просмотрите действующую конфигурацию agentgateway, например параметры запуска из раздела `config`.

      ```sh
      curl -s http://localhost:15000/config_dump | jq '.config.logging'
      ```

      Пример вывода:

      ```json
      {
        "filter": null,
        "fields": {
          "remove": [],
          "add": {}
        },
        "level": "info",
        "format": "text",
        "database": null
      }
      ```
{{% /version %}}

> [!IMPORTANT]
> Обновление заменяет весь файл конфигурации, а не только изменённые поля. Значение, отсутствующее в файле значений, возвращается к значению чарта по умолчанию. Поэтому при каждом обновлении передавайте полный файл значений либо используйте `--reuse-values` для сохранения значений предыдущей ревизии. В режиме чарта `database`, запускающем agentgateway в режиме хранения `hybrid`, обновление заменяет только базовую конфигурацию ConfigMap, не затрагивая ресурсы, сохранённые интерфейсом в базе данных.

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
## Обновление ресурсов с agctl {#agctl}

Для обновления отдельных ресурсов через API работающего шлюза используйте `agctl standalone apply`. О месте записи CLI в каждом режиме хранения см. [Поведение хранилища]({{< link-hextra path="/documentation/operations/config-resources/#storage-behavior" >}}).

1. [Установите agctl и подключите его к шлюзу]({{< link-hextra path="/documentation/operations/config-resources/#connect" >}}).
2. Экспортируйте нужный ресурс. Замените `example-model` моделью из вывода `agctl standalone get llm.model`.

   ```sh
   agctl standalone get llm.model example-model -o yaml --no-metadata > model.yaml
   ```

3. Отредактируйте поля `value` ресурса и примените его.

   ```sh
   agctl standalone apply -f model.yaml
   agctl standalone get llm.model example-model -o yaml
   ```

Команда `apply` принимает документы ресурсов с `kind` и `value`, как показано в разделе [Управление ресурсами конфигурации]({{< link-hextra path="/documentation/operations/config-resources/#apply" >}}). Она не принимает полный файл `config.yaml`. Для изменения параметров запуска, например `config.database` или `config.adminAddr`, отредактируйте файл конфигурации и перезапустите agentgateway, как описано выше.
{{< /version >}}

## Следующие шаги {#next-steps}

* [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}): изменение возможности записи конфигурации через интерфейс.
* [Обновление agentgateway]({{< link-hextra path="/documentation/operations/upgrade/" >}}) до новой версии.
* [Просмотр конфигурации agentgateway]({{< link-hextra path="/documentation/operations/inspect-config/" >}}): проверка конфигурации, загруженной работающим экземпляром.
