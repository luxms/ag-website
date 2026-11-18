Чтобы запустить agentgateway как отдельный исполняемый файл, скачайте, установите и настройте его на локальном компьютере или сервере по следующим инструкциям.

## Установка исполняемого файла {#binary}

{{% steps %}}

### Скачивание и установка {#download-and-install}

{{< reuse "agw-docs/standalone/binary-install.md" >}}

### Проверка установки {#verify-the-installation}

Убедитесь, что исполняемый файл `agentgateway` установлен.

```shell
agentgateway --version
```

{{< reuse "agw-docs/standalone/binary-version-output.md" >}}

### Запуск agentgateway {#run-agentgateway}

Запустите исполняемый файл без аргументов, чтобы agentgateway создал файл конфигурации и запустился с ним.

```sh
agentgateway
```

Agentgateway создаёт файл `config.yaml` в каталоге конфигурации пользователя: `$XDG_CONFIG_HOME/agentgateway`, если эта переменная задана, или `~/.config/agentgateway` в противном случае. Сгенерированный файл настраивает шлюз `default` на порту 4000, подключает к нему веб-интерфейс и указывает базу данных SQLite в том же каталоге. База данных обеспечивает работу страниц **Analytics** и **Logs** веб-интерфейса и других функций, которые записывают данные во время работы agentgateway. Подробнее см. в разделе [База данных]({{< link-hextra path="/documentation/setup/database/" >}}).

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  database:
    url: sqlite:///home/example/.config/agentgateway/data.db
gateways:
  default:
    port: 4000
ui:
  gateways: default
```

Agentgateway не перезаписывает существующий файл, поэтому при последующих запусках использует конфигурацию, созданную при первом запуске.

Чтобы использовать свой файл конфигурации, передайте его с параметром `-f`. В качестве готовой основы попробуйте [этот пример файла конфигурации](https://agentgateway.dev/examples/mcp-basic/config.yaml). Agentgateway отслеживает изменения файла и перечитывает его, поэтому для изменения маршрута или политики не нужно перезапускать процесс. Подробнее см. в разделе [Обновление конфигурации]({{< link-hextra path="/documentation/setup/update/" >}}).

Agentgateway не добавляет настройки базы данных в предоставленный вами файл. Чтобы использовать страницы **Analytics** и **Logs** со своим файлом, добавьте поле `config.database` самостоятельно. Подробнее см. в разделе [База данных]({{< link-hextra path="/documentation/setup/database/" >}}).

```sh
agentgateway -f config.yaml
```

### Открытие веб-интерфейса {#open-the-ui}

Agentgateway включает встроенный веб-интерфейс, который работает вместе с прокси. В нём можно просматривать загруженную конфигурацию и управлять шлюзами, маршрутами, провайдерами LLM и MCP-серверами без перезапуска процесса.

Адрес веб-интерфейса зависит от того, какую из двух предыдущих команд вы выполнили.

* **Сгенерированная конфигурация**: файл подключает веб-интерфейс к шлюзу `default`, поэтому он доступен по адресу <http://localhost:4000/ui>.
* **Ваш файл конфигурации**: если в файле нет раздела `ui`, веб-интерфейс доступен только через административный интерфейс. По умолчанию его адрес — <http://localhost:15000/ui>, доступный только с этого хоста. Добавьте раздел `ui` с указанием шлюза, чтобы открыть веб-интерфейс на порту шлюза.

{{< reuse-image src="img/agentgateway-ui-landing.png" srcDark="img/agentgateway-ui-landing-dark.png" >}}

Подробнее см. в разделе [Запуск веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}).

{{% /steps %}}

## Дальнейшие действия {#next-steps}

* [Настройте веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/" >}}), чтобы открыть его, предоставить к нему доступ и защитить его.
* [Настройте базу данных]({{< link-hextra path="/documentation/setup/database/" >}}) для страниц **Analytics** и **Logs**, а также бюджетов API-ключей.
* [Выберите место хранения конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).
* [Обновите конфигурацию]({{< link-hextra path="/documentation/setup/update/" >}}) после запуска agentgateway.
* [Обновите agentgateway]({{< link-hextra path="/documentation/operations/upgrade/" >}}) до новой версии.
