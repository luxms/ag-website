Чтобы запустить agentgateway в контейнере, выполните следующие действия: запустите контейнер, проверьте его работу и откройте веб-интерфейс. Официальные образы agentgateway публикуются в `{{< reuse "agw-docs/standalone/image-ref.md" >}}`.

## Запуск контейнера {#docker}

{{% steps %}}

### Запуск контейнера {#start-the-container}

Вы можете смонтировать каталог, в котором agentgateway создаст файл конфигурации, или смонтировать собственный файл конфигурации.

{{< tabs >}}
{{% tab name="Монтирование каталога" %}}

Смонтируйте доступный для записи каталог по пути `/config`. При первом запуске agentgateway создаёт в нём конфигурацию по умолчанию в файле `config.yaml` и базу данных SQLite рядом с ним.

```sh
mkdir agentgateway-config
docker run -d \
  --name agentgateway \
  --user "$(id -u):$(id -g)" \
  -v "$PWD/agentgateway-config:/config" \
  -p 4000:4000 \
  {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}}
```

Флаг `--user` позволяет контейнеру читать и изменять смонтированный каталог от имени вашего пользователя. Сгенерированная конфигурация включает базу данных SQLite и открывает веб-интерфейс на шлюзе `default`. База данных хранит аналитику LLM, журналы и другие данные времени выполнения. Подробнее см. в разделе [База данных]({{< link-hextra path="/documentation/setup/database/" >}}).

Сгенерированная конфигурация выглядит так:

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  database:
    url: sqlite:///config/data.db
gateways:
  default:
    port: 4000
ui:
  gateways: default
```

{{% /tab %}}
{{% tab name="Монтирование файла конфигурации" %}}

Смонтируйте файл конфигурации и передайте его с помощью `-f`. Добавьте настройки базы данных и веб-интерфейса: в предоставленные файлы параметры по умолчанию не добавляются.

1. Создайте файл конфигурации с настройками базы данных и веб-интерфейса из примера.

   Поле `config.database.url` задаёт путь к файлу SQLite. Поле `ui.gateways` открывает веб-интерфейс на шлюзе `default`. Для более полного начального варианта добавьте эти настройки в [пример файла конфигурации](https://agentgateway.dev/examples/mcp-basic/config.yaml).

   ```sh
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     database:
       url: sqlite:///data/data.db
   gateways:
     default:
       port: 4000
   ui:
     gateways: default
   EOF
   ```

2. Запустите контейнер с файлом конфигурации и доступным для записи каталогом `/data` для SQLite.

   Оставьте смонтированный файл конфигурации доступным для записи, чтобы сохранять изменения из веб-интерфейса. Подробнее о базе данных см. в разделе [База данных]({{< link-hextra path="/documentation/setup/database/#own-file" >}}).

   ```sh
   mkdir -p data
   docker run -d \
     --name agentgateway \
     --user "$(id -u):$(id -g)" \
     -v "$PWD/config.yaml:/config.yaml" \
     -v "$PWD/data:/data" \
     -p 4000:4000 \
     {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}} \
     -f /config.yaml
   ```

Подробнее о сохранении изменений из веб-интерфейса см. в разделе [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).

> [!IMPORTANT]
> По умолчанию административный интерфейс слушает `localhost:15000` — адрес обратной петли самого контейнера, поэтому публикация порта 15000 не делает его доступным с вашего хоста. Откройте веб-интерфейс на порту шлюза, как в сгенерированной конфигурации. Это поддерживаемый способ доступа, и только он позволяет настроить аутентификацию. Подробнее см. в разделе [Доступ к веб-интерфейсу в контейнере]({{< link-hextra path="/documentation/operations/debug/#docker-admin-addr" >}}).

{{% /tab %}}
{{< /tabs >}}

### Проверка работы контейнера {#verify-that-the-container-runs}

Проверьте состояние контейнера.

```sh
docker ps --filter name=agentgateway
```

Пример вывода:

```
CONTAINER ID   IMAGE                                         COMMAND               CREATED         STATUS         PORTS                                         NAMES
8bac1aad45ba   {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}}   "/app/agentgateway"   5 seconds ago   Up 4 seconds   0.0.0.0:4000->4000/tcp, [::]:4000->4000/tcp   agentgateway
```

### Определение адреса веб-интерфейса {#find-the-ui-address}

Проверьте журналы. Agentgateway записывает в них путь к загруженному файлу конфигурации и адрес веб-интерфейса.

```sh
docker logs agentgateway
```

Пример вывода:

```
info	state_manager	loaded config from File("/config/config.yaml")
info	state_manager	Watching config file: /config/config.yaml
info	app	serving UI at http://localhost:4000/ui
info	proxy::gateway	started bind	bind="bind/4000"
```

### Открытие веб-интерфейса {#open-the-ui}

Откройте адрес из журнала, например <http://localhost:4000/ui>, чтобы начать работу.

{{< reuse-image src="img/agentgateway-ui-landing.png" srcDark="img/agentgateway-ui-landing-dark.png" >}}

{{% /steps %}}

## Запуск с Docker Compose {#compose}

Docker Compose использует тот же подход, что и команда `docker run`.

{{% steps %}}

### Создание файла Compose {#create-the-compose-file}

Создайте файл `compose.yaml`. В поле `user` укажите идентификаторы своего пользователя и группы, чтобы контейнер мог записывать данные в смонтированный каталог.

```yaml
services:
  agentgateway:
    container_name: agentgateway
    restart: unless-stopped
    image: {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}}
    # Replace with your user and group IDs, such as the output of: id -u && id -g
    user: "1000:1000"
    ports:
      - "4000:4000"
    volumes:
      - ./agentgateway-config:/config
```

### Запуск сервиса {#start-the-service}

Создайте каталог конфигурации и запустите сервис. При первом запуске agentgateway создаёт в каталоге файл конфигурации.

```sh
mkdir agentgateway-config
docker compose up -d
```

### Проверка работы сервиса {#verify-that-the-service-runs}

Проверьте состояние сервиса.

```sh
docker compose ps
```

Пример вывода:

```
NAME           IMAGE                                         COMMAND               SERVICE        CREATED         STATUS         PORTS
agentgateway   {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}}   "/app/agentgateway"   agentgateway   9 seconds ago   Up 8 seconds   0.0.0.0:4000->4000/tcp, [::]:4000->4000/tcp
```

### Открытие веб-интерфейса {#open-the-ui-1}

Откройте <http://localhost:4000/ui>, чтобы начать работу.

{{< reuse-image src="img/agentgateway-ui-landing.png" srcDark="img/agentgateway-ui-landing-dark.png" >}}

{{% /steps %}}

## Очистка {#cleanup}

{{< tabs >}}
{{% tab name="Docker" %}}
Остановите и удалите контейнер.

```sh
docker rm -f agentgateway
```
{{% /tab %}}
{{% tab name="Docker Compose" %}}
Остановите и удалите сервис.

```sh
docker compose down
```
{{% /tab %}}
{{< /tabs >}}

Agentgateway оставляет файл конфигурации и базу данных SQLite в смонтированном каталоге. Если они больше не нужны, удалите и этот каталог.

## Дальнейшие действия {#next-steps}

* [Настройте веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/" >}}), чтобы открыть его, предоставить к нему доступ и защитить его.
* [Настройте базу данных]({{< link-hextra path="/documentation/setup/database/" >}}) для страниц **Analytics** и **Logs**, а также бюджетов API-ключей.
* [Выберите место хранения конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).
* [Обновите конфигурацию]({{< link-hextra path="/documentation/setup/update/" >}}) после запуска контейнера.
* [Обновите agentgateway]({{< link-hextra path="/documentation/operations/upgrade/" >}}), чтобы использовать новый тег образа.
