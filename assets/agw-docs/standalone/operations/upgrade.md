## Обзор {#about}

Обновление заменяет исполняемый файл или образ agentgateway. Конфигурация остаётся в файле, смонтированном томе или ConfigMap, которые обновление не изменяет. Для изменения самой конфигурации см. [Обновление конфигурации]({{< link-hextra path="/documentation/setup/update/" >}}).

Любой способ требует перезапуска процесса agentgateway: новый исполняемый файл не может заменить уже работающий процесс. Запланируйте краткий перерыв в передаче трафика или запустите несколько экземпляров за балансировщиком нагрузки.

{{% version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
> [!WARNING]
> При обновлении с предыдущей версии agentgateway создаёт ключ сеансов MCP при первом запуске, если вы не задали `SESSION_KEY` или `config.session.key`. Сеансы MCP, установленные до обновления, отклоняются: клиентам нужно начать новые. Место сохранения ключа зависит от режима хранения. В режиме `file` agentgateway записывает ключ в файл конфигурации, который может находиться под контролем версий. В режиме `hybrid` ключ сохраняется в базе данных. Чтобы избежать записи, задайте собственный ключ в `SESSION_KEY` до обновления либо задайте `SESSION_KEY` или `config.session.key` равным `disabled`, чтобы оставить идентификаторы сеансов незашифрованными. Подробнее см. [Ключ сеанса]({{< link-hextra path="/integrations/mcp/servers/http/#session-key" >}}).
{{% /version %}}

## Перед началом {#before-you-begin}

1. {{< reuse "agw-docs/standalone/operations/upgrade-release-notes.md" >}}

2. **Необязательно**: задайте текущую версию для возможного отката, например {{< reuse "agw-docs/versions/patch_n-1.md" >}} в следующем примере.

   ```sh
   agentgateway --version
   ```

   ```json
   {
     "version": "{{< reuse "agw-docs/versions/patch_n-1.md" >}}",
     ...
   }
   ```

   ```sh
   export OLD_VERSION={{< reuse "agw-docs/versions/patch_n-1.md" >}}
   ```

3. Задайте целевую версию обновления в переменной среды, например {{< reuse "agw-docs/versions/patch_n+1.md" >}} в следующем примере.

   ```sh
   export NEW_VERSION={{< reuse "agw-docs/versions/patch_n+1.md" >}}
   ```

## Обновление {#upgrade}

Действия зависят от способа установки: каждый из них по-своему доставляет исполняемый файл agentgateway.

### Исполняемый файл {#binary}

Повторно запустите скрипт установки с нужной версией. Скрипт обнаруживает и заменяет установленный исполняемый файл, сохраняя файл конфигурации.

1. Проверьте текущую версию.

   ```sh
   agentgateway --version
   ```

   Пример вывода:

   ```json
   {
     "version": "{{< reuse "agw-docs/versions/patch_n-1.md" >}}",
     "git_revision": "90f7b25855fb5f5fbefcc16855206040cba9b77d",
     "rust_version": "1.89.0",
     "build_profile": "release",
     "build_target": "x86_64-unknown-linux-musl"
   }
   ```

2. Остановите работающий процесс agentgateway.

{{< reuse "agw-docs/standalone/operations/upgrade-binary-install.md" >}}

4. Проверьте новую версию.

   ```sh
   agentgateway --version
   ```

5. Снова запустите agentgateway с файлом конфигурации.

   ```sh
   agentgateway -f config.yaml
   ```

### Docker {#docker}

Пересоздайте контейнер из нового тега образа с тем же путём монтирования конфигурации. Файл конфигурации и база данных SQLite в смонтированном каталоге сохранятся: они находятся на томе, а не в контейнере.

1. Загрузите новый образ.

   ```sh
   docker pull {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}}
   ```

2. Остановите и удалите работающий контейнер. Конфигурация в смонтированном каталоге сохранится.

   ```sh
   docker rm -f agentgateway
   ```

3. Запустите контейнер из нового тега с прежними монтированиями и опубликованными портами.

   ```sh
   docker run -d --name agentgateway \
     --user "$(id -u):$(id -g)" \
     -v "$PWD/agentgateway-config:/config" \
     -p 4000:4000 \
     {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}}
   ```

4. Проверьте версию в новом контейнере.

   ```sh
   docker exec agentgateway /app/agentgateway --version
   ```

{{% version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
5. Убедитесь, что конфигурация сохранилась, например проверьте действующую конфигурацию.

   ```sh
   curl -s http://localhost:4000/api/config/effective | jq
   ```
{{% /version %}}
{{% version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
5. Убедитесь, что новая версия загрузила конфигурацию. Поле `configReload` конечной точки `/api/runtime` сообщает об успешности последней загрузки.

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
{{% /version %}}

В Docker Compose измените тег `image` в файле `compose.yaml` и пересоздайте сервис.

```sh
docker compose pull
docker compose up -d
```

### Helm {#helm}

Обновите версию чарта. Чарт заново формирует ConfigMap из значений Helm и выполняет обновление Deployment.

1. Проверьте текущие версии чарта и приложения.

   ```sh
   helm list -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

   Пример вывода:

   ```txt
   NAME                    NAMESPACE           REVISION  STATUS    CHART                          APP VERSION
   {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} agentgateway-system 3         deployed  {{< reuse "agw-docs/standalone/helm-standalone-chart-name.md" >}}-{{< reuse "agw-docs/versions/patch_n-1.md" >}}  {{< reuse "agw-docs/versions/patch_n-1.md" >}}
   ```

2. Обновите релиз до новой версии чарта.

   {{< tabs >}}
   {{% tab name="Обновить версию с прежними значениями" %}}
   ```sh
   helm upgrade -i {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
     --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --reuse-values \
     --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}}
   ```
   {{% /tab %}}
   {{% tab name="Обновить версию и значения" %}}
   ```sh
   helm upgrade -i {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
     --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}} \
     -f values.yaml
   ```
   {{% /tab %}}
   {{< /tabs >}}

3. Наблюдайте за развёртыванием.

   ```sh
   kubectl rollout status deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

4. Проверьте новую версию.

   ```sh
   helm list -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

> [!IMPORTANT]
> `--reuse-values` сохраняет значения предыдущей ревизии, что подходит для изменения только версии. Если вместо этого вы передаёте `-f values.yaml`, используйте полный файл значений: пропущенные параметры возвращаются к значениям чарта по умолчанию. Это касается и `mode`: неполный файл может переключить релиз из режима `database` обратно в хранилище только для чтения. Подробнее см. [Обновление конфигурации]({{< link-hextra path="/documentation/setup/update/#helm" >}}).

По умолчанию `replicaCount` равен `1`, поэтому при развёртывании возможен краткий перерыв в передаче трафика. Чтобы один под продолжал обслуживать трафик во время запуска нового, задайте `replicaCount` больше `1`.

## Откат {#rollback}

Вернитесь к предыдущей версии.

> [!WARNING]
> Откат на старую версию после записи agentgateway в базу данных может завершиться неудачно, если новая версия изменила схему. В режиме хранения `hybrid` создайте резервную копию базы данных перед обновлением. Подробнее см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}} Это касается и базы данных журналов запросов, настроенной через `config.logging.database` или `config.database`. После миграции такой базы PostgreSQL при обновлении предыдущая версия не запускается, пока не удалены новые записи миграций. Подробнее см. [Миграции схемы]({{< link-hextra path="/documentation/observability/access-logs/database/#schema-migrations" >}}).{{< /version >}}

{{< tabs >}}
{{% tab name="Исполняемый файл" %}}
{{< reuse "agw-docs/standalone/operations/rollback-binary.md" >}}
{{% /tab %}}
{{% tab name="Docker" %}}
Пересоздайте контейнер из предыдущего тега. Поскольку конфигурация находится на томе, восстанавливать её не требуется.

```sh
docker rm -f agentgateway
docker run -d --name agentgateway \
  --user "$(id -u):$(id -g)" \
  -v "$PWD/agentgateway-config:/config" \
  -p 4000:4000 \
  {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/standalone/image-tag-prefix.md" >}}$OLD_VERSION
```
{{% /tab %}}
{{% tab name="Helm" %}}
Helm хранит историю релиза и позволяет вернуться к предыдущей ревизии.

1. Просмотрите историю ревизий.

   ```sh
   helm history {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

2. Выполните откат к нужной ревизии.

   ```sh
   helm rollback {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} <$REVISION> \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```
{{% /tab %}}
{{< /tabs >}}

## Дальнейшие действия {#next-steps}

* [Обновите конфигурацию]({{< link-hextra path="/documentation/setup/update/" >}}) для изменения настроек agentgateway вместо версии.
* [Просмотрите конфигурацию agentgateway]({{< link-hextra path="/documentation/operations/inspect-config/" >}}) для проверки данных, загруженных обновлённым экземпляром.
* [Отладьте agentgateway]({{< link-hextra path="/documentation/operations/debug/" >}}), если экземпляр не запускается после обновления.
