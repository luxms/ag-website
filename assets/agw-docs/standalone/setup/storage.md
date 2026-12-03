## Обзор {#about}

Agentgateway всегда читает файл конфигурации при запуске. Выберите режим хранения, чтобы управлять сохранением обновлений конфигурации во время работы, например через интерфейс или запросы к API ресурсов конфигурации.

> [!NOTE]
> Эта страница описывает режим хранения только конфигурации agentgateway. О поле `config.database`, выборе между SQLite и PostgreSQL и других возможностях, использующих ту же базу данных, см. [База данных]({{< link-hextra path="/documentation/setup/database/" >}}).

### Режимы хранения {#storage-modes}

Задайте режим в поле `config.storage.mode` файла конфигурации. Допустимые литеральные значения: `file`, `hybrid` и `readOnly`. Поле находится в разделе `config`, поэтому agentgateway применяет его только при запуске: изменение вступает в силу после перезапуска.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  storage:
    mode: hybrid          # file, hybrid, or readOnly
  database:
    url: sqlite:///config/data.db   # required only in hybrid mode
gateways:
  default:
    port: 4000
ui:
  gateways: default
```

Следующая таблица поясняет поведение режимов.

| Режим | Действие при записи | Требуется база данных |
| --- | --- | --- |
| `file` (по умолчанию) | Agentgateway записывает ресурс в файл конфигурации, добавляя раздел, если его ещё нет. | Нет |
| `hybrid` | Agentgateway использует файл конфигурации как базу только для чтения и сохраняет ресурс в базе данных. При чтении сохранённые ресурсы накладываются на базовую конфигурацию. | Да |
| `readOnly` | Agentgateway отклоняет запись с ответом `403` и сообщением `UI is configured as read-only`. Это также относится к **Refresh base costs** на странице **LLM Costs**. Подробнее см. [Стоимость моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}). | Нет |

В режиме `hybrid` agentgateway никогда не записывает изменения обратно в файл конфигурации. Ресурс, настроенный через интерфейс или API, сохраняется в базе данных и накладывается на значение файла при чтении конфигурации. Через интерфейс или API можно обновлять лишь определённые ресурсы. Подробнее см. [Что хранится в базе данных](#what-the-database-stores).

> [!NOTE]
> Helm-чарт использует собственное значение `mode` с вариантами `readonly` и `database`, которые преобразуются в значения `file` и `hybrid` поля `config.storage.mode`. Подробнее см. [Helm](#helm).

### Что хранится в базе данных {#what-the-database-stores}

База данных содержит только типы ресурсов из следующей таблицы. Всё остальное, например раздел `config` и структура самого файла, берётся из файла конфигурации.

| Область | Типы ресурсов, сохраняемые в базе данных |
| --- | --- |
| LLM | Поставщики, модели, виртуальные модели, ключи API и политики |
| MCP | Цели, политики и настройки |
| Трафик | Шлюзы, маршруты и маршруты TCP |
| Интерфейс | Политики и каталог моделей |

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
Помимо этих ресурсов база данных хранит ключ сессий MCP, генерируемый agentgateway, если вы не задали свой. Поэтому все экземпляры с общей базой данных шифруют идентификаторы сессий одним ключом. Это не ресурс конфигурации, и интерфейс и API ресурсов его не показывают. Любой обладатель доступа на чтение базы данных может прочитать ключ. Подробнее см. [Ключ сессии]({{< link-hextra path="/integrations/mcp/servers/http/#session-key" >}}).
{{< /version >}}

Слой базы данных только добавляет ресурсы и не заменяет уже определённые в файле. Например, в режиме `hybrid` можно добавить шлюз через интерфейс, и agentgateway будет обслуживать его вместе со шлюзами из файла. Но при сохранении ресурса с именем, уже существующим в файле, agentgateway отклонит запись с ответом `409`.

```txt
"config resource traffic.gateway/default conflicts with file-owned resource"
```

Чтобы изменить ресурс, уже определённый в файле, либо поле, которое нельзя сохранить в базе данных, например любое поле раздела верхнего уровня `config`, отредактируйте файл конфигурации, читаемый agentgateway при запуске.

### Различия способов установки {#how-each-installation-method-differs}

Все три режима доступны при всех трёх способах установки, поскольку режим задаётся полем одного и того же файла конфигурации. Различаются возможность записи в файл и способ задания режима.

| Способ | Файл конфигурации | Поведение по умолчанию |
| --- | --- | --- |
| [Бинарный файл]({{< link-hextra path="/documentation/setup/install/binary/" >}}) | Локальный файл, доступный для записи. | Режим `file`. Изменения интерфейса сохраняются в файл. Сгенерированная конфигурация также задаёт SQLite для локальных возможностей среды выполнения, поэтому режим `hybrid` не требует дополнительной настройки. |
| [Docker]({{< link-hextra path="/documentation/setup/install/docker/" >}}) | Подключённый файл или каталог, доступный для записи, если не подключён только для чтения. | Режим `file`. Изменения интерфейса сохраняются в файл на хосте. Режим `hybrid` требует дополнительной настройки базы данных. |
| [Helm]({{< link-hextra path="/documentation/setup/install/helm/" >}}) | ConfigMap, создаваемый чартом из значений и подключаемый только для чтения. | Чарт задаёт режим `file`, но из-за подключения только для чтения сохранение из интерфейса завершается ошибкой. Задайте значение чарта `mode` равным `database`, чтобы переключиться на `hybrid` и сохранять изменения в [PostgreSQL](#deploy-postgresql). |

При запуске исполняемого файла или Docker вы задаёте `config.storage.mode` в своём файле, и все три режима доступны напрямую. В Helm чарт выводит `config.storage.mode` из собственного значения `mode` и перезаписывает вручную заданное поле, поэтому предлагает только хранение `file` и `hybrid`.

## Бинарный файл и Docker {#binary-docker}

При запуске исполняемого файла или Docker файл конфигурации доступен для записи, поэтому режим `file` по умолчанию работает без дополнительной настройки и интерфейс может сохранять изменения.

### Режим `file` {#file-mode}

Используйте режим `file`, чтобы интерфейс сохранял изменения в тот же файл конфигурации, который вы редактируете вручную. Дополнительная настройка не нужна: `file` используется по умолчанию. Следующие шаги проверяют поведение и показывают, что записывает agentgateway.

1. Проверьте режим хранения работающего экземпляра.

   ```sh
   curl -s http://localhost:15000/api/runtime | jq '.ui.configStoreMode'
   ```

   Пример вывода:

   ```txt
   "file"
   ```

2. Добавьте сервер MCP. Интерфейс и API ресурсов конфигурации записывают данные в одно место: используйте любой способ.

   {{< tabs >}}
   {{% tab name="Интерфейс" %}}
   1. Откройте [интерфейс](http://localhost:15000/ui) в браузере.

   2. В навигации нажмите **MCP**. Если в файле конфигурации ещё нет раздела `mcp`, пункт называется **Get started**. Нажмите его, затем **Enable**, чтобы agentgateway добавил раздел в файл. Если раздел `mcp` уже есть, пункт называется **Servers**, и этот шаг можно пропустить.

   3. На странице **MCP Servers** нажмите **Add server**.

   4. Введите **Server name**, например `my-target`, оставьте транспорт **Streamable HTTP** и введите **URL** сервера MCP, например `http://example.com/mcp`.

      {{< reuse-image src="img/agentgateway-ui-storage-file-add-server.png" srcDark="img/agentgateway-ui-storage-file-add-server-dark.png" >}}

   5. Нажмите **Save server**. Agentgateway записывает сервер в файл конфигурации, перезагружает его и подтверждает сохранение сообщением **Configuration saved**.

      {{< reuse-image src="img/agentgateway-ui-storage-file-saved.png" srcDark="img/agentgateway-ui-storage-file-saved-dark.png" >}}
   {{% /tab %}}
   {{% tab name="API" %}}
   Отправьте тот же запрос, который интерфейс отправляет при сохранении сервера. Это `PUT` к API ресурсов конфигурации для типа `mcp.target`; тело содержит список целей MCP, который должен храниться для этого типа ресурса.

   ```sh
   curl -s -X PUT http://localhost:15000/api/config/resources/mcp.target \
     -H 'Content-Type: application/json' \
     -d '{"resources":[{"value":{"name":"my-target","mcp":{"host":"http://example.com/mcp"}}}]}'
   ```
   {{% /tab %}}
   {{< /tabs >}}

3. Просмотрите файл конфигурации. Agentgateway добавил сервер и создал отсутствовавший раздел `mcp`.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 4000
   ui:
     gateways: default
   mcp:
     targets:
     - name: my-target
       mcp:
         host: http://example.com/mcp
   ```

   > [!NOTE]
   > Если MCP включён через интерфейс, раздел `mcp` также содержит поле `port`: действие **Enable** записывает порт возможности по умолчанию вместе с пустым списком `targets`.

Agentgateway сохраняет комментарий схемы в начале файла и перезагружает файл после записи.{{< version exclude-if="1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}} Agentgateway редактирует файл на месте, сохраняя и остальные комментарии.{{< /version >}}{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}} Если редактирование на месте невозможно, agentgateway перезаписывает файл целиком, и эти комментарии теряются.{{< /version >}}

> [!IMPORTANT]
> В этом режиме интерфейс не только читает файл конфигурации, но и записывает его. Если конфигурация хранится в системе контроля версий или генерируется другим инструментом, используйте режим `readOnly` или `hybrid`, чтобы изменение через интерфейс не перезаписало файл.

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
Agentgateway также записывает файл при запуске, если ключ сессий MCP не задан. Он генерирует ключ и сохраняет его в поле `config.session.key` с комментарием о генерации. Интерфейс и административная конечная точка `/api/config` показывают файл как есть, включая ключ и другие секреты. Подробнее см. [Защита интерфейса]({{< link-hextra path="/documentation/setup/ui/secure-ui/" >}}). Чтобы не хранить ключ в файле, задайте переменную окружения `SESSION_KEY`. Подробнее см. [Ключ сессии]({{< link-hextra path="/integrations/mcp/servers/http/#session-key" >}}).
{{< /version >}}

### Режим `hybrid` {#binary-hybrid}

Используйте режим `hybrid`, чтобы файл конфигурации оставался неизменным, а изменения интерфейса сохранялись отдельно. Agentgateway принимает URL `postgres://` или `postgresql://` для PostgreSQL, а любое другое значение считает путём к базе SQLite.

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
{{< reuse "agw-docs/snippets/standalone-hybrid-env-expansion.md" >}}
{{< /version >}}

1. Задайте режим хранения и URL базы данных в файле конфигурации. В сгенерированной конфигурации уже есть поле `database`, указывающее на файл SQLite рядом с файлом конфигурации. В этом случае добавьте только поле `storage`.

   Пример также добавляет пустой раздел `mcp`. В режиме `hybrid` agentgateway считает файл базовой конфигурацией только для чтения: интерфейс может добавлять лишь ресурсы внутри существующего раздела, но не сам раздел. Подробнее см. [Разделы должны существовать в файле](#sections-must-exist).

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     storage:
       mode: hybrid
     database:
       url: sqlite:///config/data.db
   gateways:
     default:
       port: 4000
   ui:
     gateways: default
   mcp:
     targets: []
   ```

2. Перезапустите agentgateway. Раздел `config` применяется при запуске, поэтому новый режим вступит в силу только после перезапуска. Подробнее см. [Поля, требующие перезапуска]({{< link-hextra path="/documentation/setup/update/#restart-required" >}}).

   {{< tabs >}}
   {{% tab name="Бинарный файл" %}}
   Остановите текущий процесс, например сочетанием `ctrl+c`, и запустите снова.

   ```sh
   agentgateway -f config.yaml
   ```
   {{% /tab %}}
   {{% tab name="Docker" %}}
   ```sh
   docker restart <container-name>
   ```
   {{% /tab %}}
   {{< /tabs >}}

3. Проверьте режим хранения.

   ```sh
   curl -s http://localhost:15000/api/runtime | jq '.ui.configStoreMode'
   ```

   Пример вывода:

   ```txt
   "hybrid"
   ```

4. Добавьте сервер MCP. Интерфейс и API ресурсов конфигурации записывают данные в одно место: используйте любой способ.

   {{< tabs >}}
   {{% tab name="Интерфейс" %}}
   1. Откройте [интерфейс](http://localhost:15000/ui) в браузере.

   2. В навигации нажмите **MCP** > **Servers**, затем **Add server**.

   3. Введите **Server name**, например `persisted-target`, оставьте транспорт **Streamable HTTP** и введите **URL** сервера MCP, например `http://example.com/mcp`.

      {{< reuse-image src="img/agentgateway-ui-storage-add-server.png" srcDark="img/agentgateway-ui-storage-add-server-dark.png" >}}

   4. Нажмите **Save server**. Agentgateway сохраняет сервер в базе данных, не меняя файл конфигурации, и подтверждает сохранение сообщением **Configuration saved**.

      {{< reuse-image src="img/agentgateway-ui-storage-server-saved.png" srcDark="img/agentgateway-ui-storage-server-saved-dark.png" >}}

   > [!NOTE]
   > Пункт **Servers** доступен только потому, что файл конфигурации уже содержит раздел `mcp`. Без него отображается **Get started**, а нажатие **Enable** завершается ошибкой `File configuration is read-only in hybrid mode`. Подробнее см. [Разделы должны существовать в файле](#sections-must-exist).
   {{% /tab %}}
   {{% tab name="API" %}}
   Отправьте тот же запрос, который интерфейс отправляет при сохранении сервера.

   ```sh
   curl -s -X PUT http://localhost:15000/api/config/resources/mcp.target \
     -H 'Content-Type: application/json' \
     -d '{"resources":[{"value":{"name":"persisted-target","mcp":{"host":"http://example.com/mcp"}}}]}'
   ```

   Agentgateway возвращает сохранённый ресурс с ревизией и временными метками, отслеживаемыми в базе данных.

   ```json
   {"resources":[{"kind":"mcp.target","id":"persisted-target","value":{"name":"persisted-target","mcp":{"host":"http://example.com/mcp"}},"revision":1,"createdAt":"2026-08-21T21:51:21.951418797Z","updatedAt":"2026-08-21T21:51:21.951418797Z"}]}
   ```
   {{% /tab %}}
   {{< /tabs >}}

5. Убедитесь, что файл конфигурации не изменился. Раздел `mcp` остаётся пустым: agentgateway сохранил сервер в базе данных, а не добавил его сюда. В режиме `file` то же сохранение добавило бы цель в этот список.

   ```sh
   cat config.yaml
   ```

   Пример вывода:

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     storage:
       mode: hybrid
     database:
       url: sqlite:///config/data.db
   gateways:
     default:
       port: 4000
   ui:
     gateways: default
   mcp:
     targets: []
   ```

6. Убедитесь, что итоговая конфигурация всё равно включает сервер. Agentgateway объединяет сохранённый ресурс с файлом.

   ```sh
   curl -s http://localhost:15000/api/config/effective | jq -c '.mcp'
   ```

   Пример вывода:

   ```json
   {"targets":[{"name":"persisted-target","mcp":{"host":"http://example.com/mcp"}}]}
   ```

7. Снова перезапустите agentgateway и убедитесь, что сервер по-прежнему сохранён.

   ```sh
   curl -s http://localhost:15000/api/config/resources | jq '.resources[].id'
   ```

   Пример вывода:

   ```txt
   "persisted-target"
   ```

### Режим `readOnly` {#binary-readonly}

Используйте режим `readOnly`, когда файл конфигурации — единственный источник истины, а интерфейс должен иметь только доступ на чтение.

1. Задайте режим в файле конфигурации.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     storage:
       mode: readOnly
   gateways:
     default:
       port: 4000
   ui:
     gateways: default
   ```

2. Перезапустите agentgateway и проверьте режим.

   ```sh
   curl -s http://localhost:15000/api/runtime | jq '.ui.configStoreMode'
   ```

   Пример вывода:

   ```txt
   "readOnly"
   ```

3. Убедитесь, что запись отклоняется.

   ```sh
   curl -s -X PUT http://localhost:15000/api/config/resources/mcp.target \
     -H 'Content-Type: application/json' \
     -d '{"resources":[{"value":{"name":"rejected","mcp":{"host":"http://example.com/mcp"}}}]}' \
     -w "\nHTTP %{http_code}\n"
   ```

   Пример вывода:

   ```txt
   "UI is configured as read-only"
   HTTP 403
   ```

В этом режиме интерфейс по-прежнему показывает действующую конфигурацию. Отклоняются только операции записи.

## Helm {#helm}

При использовании Helm-чарта файл конфигурации — это ConfigMap, создаваемый из значений Helm и подключаемый только для чтения по пути `/config`. Прокси читает файл при запуске, а значения Helm остаются источником истины.

Хранение только для чтения обеспечивает воспроизводимость развёртывания, но интерфейс не может ничего сохранить. Сохранение возвращает следующую ошибку, поскольку запись в подключённый ConfigMap запрещена.

```txt
failed to write to file `/config/config.yaml`: Read-only file system (os error 30)
```

Чтобы интерфейс мог сохранять конфигурацию, подключите экземпляр PostgreSQL к поду agentgateway и переключите Helm-чарт в режим базы данных. Тогда agentgateway использует ConfigMap как базу, а управляемые интерфейсом ресурсы хранит в базе данных. При их обновлении в интерфейсе agentgateway объединяет ресурсы базы данных с базовой конфигурацией ConfigMap.

### Режимы чарта {#chart-modes}

При установке через Helm вы не задаёте `config.storage.mode` напрямую. Вместо этого задаётся значение чарта `mode`, и чарт записывает соответствующий режим хранения agentgateway в ConfigMap.

| Значение чарта `mode` | Соответствующий режим хранения | Источник конфигурации | Сохранение через интерфейс |
| --- | --- | --- | --- |
| `readonly` (по умолчанию) | `file` | Значения Helm для настройки agentgateway. Они преобразуются и сохраняются в ConfigMap, подключённом к поду agentgateway. | Конфигурация доступна только для чтения. Изменения интерфейса отклоняются. |
| `database` | `hybrid` | Базовая конфигурация ConfigMap с дополнительным слоем PostgreSQL. | Изменения ресурсов, доступных для редактирования через интерфейс, сохраняются в базе данных. |

Всё заданное в значениях Helm относится к базовой конфигурации, включая поля, которые позднее можно редактировать через интерфейс. В режиме `database` agentgateway никогда не записывает изменения обратно в ConfigMap. Он сохраняет изменение интерфейса в базе данных и накладывает его на базовое значение при чтении конфигурации.

Для выбора режима задайте значение чарта `mode`. Не задавайте поля `config.storage.mode` и `config.database.url` в значениях Helm: чарт выводит оба из `mode` и перезаписывает вручную заданные значения. Чарт также отклоняет значение `mode`, отличное от `readonly` и `database`.

> [!IMPORTANT]
> Даже в режиме базы данных нельзя сохранить весь файл через редактор конфигурации интерфейса: подключённый файл остаётся доступным только для чтения. Считайте значения Helm источником истины для файла, а интерфейс — способом управления ресурсами, накладываемыми поверх него.

### Разделы должны существовать в файле {#sections-must-exist}

Включение возможности через интерфейс добавляет раздел в файл конфигурации, а в режиме `hybrid` agentgateway никогда не записывает этот файл. База данных может хранить ресурсы внутри раздела, но интерфейс не может добавить сам раздел.

Если в конфигурации нет раздела MCP, LLM или шлюзов, навигация показывает **Get started**, но нажатие **Enable** завершается следующей ошибкой: включение возможности требует добавления раздела в файл.

```txt
File configuration is read-only in hybrid mode. Copy the diff and update the configuration file directly.
```

Чтобы интерфейс мог настраивать разделы конфигурации, определите их в файле значений Helm, даже пустыми, как показано в примере и следующих шагах.

```yaml
config:
  mcp:
    targets: []
```

{{< version exclude-if="1.5.x,1.6.x,1.7.x" >}}
Это ограничение действует не на все операции записи ресурсов. В режиме `hybrid` ресурс `llm.policy` может создать `llm.policies` в объединённой конфигурации, даже если в базовом файле нет раздела `llm` или ресурса `llm.settings`. Ресурс `mcp.target` также может создать раздел `mcp`.
{{< /version >}}

> [!NOTE]
> Это ограничение режима `hybrid`, а не подключения только для чтения, поэтому оно относится и к исполняемому файлу или Docker в режиме `hybrid`. Только режим `file` позволяет интерфейсу добавлять раздел, поскольку только `file` записывает файл конфигурации.

### Развёртывание PostgreSQL {#deploy-postgresql}

Разверните PostgreSQL в пространстве имён релиза agentgateway. Для рабочей среды используйте управляемый сервис PostgreSQL или оператор, обеспечивающий резервное копирование и переключение при отказе. Следующие шаги позволяют развернуть один тестовый экземпляр PostgreSQL.

{{< reuse "agw-docs/standalone/helm-postgres-deploy.md" >}}

### Переключение в режим базы данных {#switch-to-database-mode}

1. Задайте `mode` равным `database` и укажите URL подключения в файле значений Helm. Agentgateway создаёт нужную схему при первом запуске, поэтому миграция не требуется. При желании заранее задайте разделы `llm` и `mcp` для последующего редактирования через интерфейс.

   {{< tabs >}}
   {{% tab name="Настройки хранения" %}}
   Переключите релиз в режим базы данных без изменения возможностей, управляемых интерфейсом. Используйте этот вариант, когда файл конфигурации управляется через значения Helm, а база данных нужна только для сохранения ресурсов уже определённых разделов.

   ```yaml
   cat <<'EOF' > values.yaml
   mode: database
   database:
     postgres:
       url: postgres://agw:${POSTGRES_PASSWORD}@postgres.{{< reuse "agw-docs/snippets/namespace.md" >}}.svc.cluster.local:5432/agw
   extraEnv:
   - name: POSTGRES_PASSWORD
     valueFrom:
       secretKeyRef:
         name: agentgateway-postgres
         key: POSTGRES_PASSWORD
   EOF
   ```
   {{% /tab %}}
   {{% tab name="Настройки хранения и разделы интерфейса" %}}
   Переключите релиз в режим базы данных и добавьте пустые разделы `llm` и `mcp`, чтобы интерфейс мог управлять моделями, провайдерами и серверами MCP. Agentgateway сохраняет добавляемые в эти разделы ресурсы в базе данных, поэтому в значениях Helm разделы остаются пустыми.

   ```yaml
   cat <<'EOF' > values.yaml
   mode: database
   database:
     postgres:
       url: postgres://agw:${POSTGRES_PASSWORD}@postgres.{{< reuse "agw-docs/snippets/namespace.md" >}}.svc.cluster.local:5432/agw
   extraEnv:
   - name: POSTGRES_PASSWORD
     valueFrom:
       secretKeyRef:
         name: agentgateway-postgres
         key: POSTGRES_PASSWORD
   config:
     gateways:
       default:
         port: 4000
     llm:
       providers: []
       models: []
       virtualModels: []
     mcp:
       targets: []
     routes:
     - matches:
       - path:
           pathPrefix: /
       backends:
       - host: httpbin.httpbin.svc.cluster.local:8000
   EOF
   ```

   Поскольку ни один раздел не задаёт `gateways`, agentgateway прикрепляет маршруты LLM и MCP к шлюзу с именем `default`. Для другого шлюза, например доступного только внутренним клиентам, задайте `gateways` в каждом разделе, например `gateways: [internal]`.
   {{% /tab %}}
   {{< /tabs >}}

   | Параметр | Описание |
   | --- | --- |
   | `mode` | Задайте `database`. Чарт отклоняет `database.postgres.url` в режиме `readonly`. |
   | `database.postgres.url` | Должен начинаться с `postgres://` или `postgresql://`. Ссылка `${POSTGRES_PASSWORD}` не даёт паролю попасть в ConfigMap. Журналы запуска содержат разрешённый URL, включая пароль. Ограничьте доступ к журналам прокси и используйте пользователя базы данных только с необходимыми правами. |
   | `extraEnv` | Загружает `POSTGRES_PASSWORD` из Secret PostgreSQL. Прокси разрешает ссылку на пароль при запуске. |

2. Обновите релиз с вашим файлом значений.

   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

3. Настройте перенаправление административного порта.

   ```sh
   kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 15000:15000
   ```

4. Убедитесь, что agentgateway теперь работает в гибридном режиме хранения.

   ```sh
   curl -s http://localhost:15000/api/runtime | jq '.ui.configStoreMode'
   ```

   Пример вывода:

   ```txt
   "hybrid"
   ```

### Добавление конфигурации через интерфейс {#add-configuration-in-the-ui}

Теперь, когда хранилище доступно для записи, добавьте сервер MCP. Интерфейс и API ресурсов конфигурации записывают данные в одно место: используйте любой способ.

> [!NOTE]
> Для шагов в интерфейсе нужен раздел `mcp` со вкладки **Настройки хранения и разделы интерфейса** предыдущего шага. Подробнее см. [Разделы должны существовать в файле](#sections-must-exist). Шаги через API работают с любым набором значений: API создаёт раздел при сохранении первой цели MCP.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
1. Откройте [интерфейс](http://localhost:15000/ui) в браузере.

2. В навигации нажмите **MCP** > **Servers**, затем **Add server**.

3. Введите **Server name**, например `persisted-target`, оставьте транспорт **Streamable HTTP** и введите **URL** сервера MCP, например `http://example.com/mcp`.

   {{< reuse-image src="img/agentgateway-ui-storage-add-server.png" srcDark="img/agentgateway-ui-storage-add-server-dark.png" >}}

4. Нажмите **Save server**. Agentgateway подтверждает сохранение сообщением **Configuration saved** и показывает сервер в списке. Сохранение успешно только потому, что хранилище доступно для записи. В режиме только для чтения по умолчанию то же действие завершается ошибкой.

   {{< reuse-image src="img/agentgateway-ui-storage-server-saved.png" srcDark="img/agentgateway-ui-storage-server-saved-dark.png" >}}
{{% /tab %}}
{{% tab name="API" %}}
Отправьте тот же запрос, который интерфейс отправляет при сохранении сервера. Это `PUT` к API ресурсов конфигурации для типа `mcp.target`; тело содержит список целей MCP, который должен храниться для этого типа ресурса. Agentgateway записывает цели из тела в базу данных, заменяя ранее сохранённые ресурсы `mcp.target`, и объединяет их с разделом `mcp` в ConfigMap. Следующий пример сохраняет одну цель `persisted-target`, проксирующую запросы к серверу MCP по адресу `http://example.com/mcp`.

```sh
curl -s -X PUT http://localhost:15000/api/config/resources/mcp.target \
  -H 'Content-Type: application/json' \
  -d '{"resources":[{"value":{"name":"persisted-target","mcp":{"host":"http://example.com/mcp"}}}]}'
```
{{% /tab %}}
{{< /tabs >}}

### Проверка сохранности конфигурации {#verify-that-configuration-persists}

1. Просмотрите итоговую конфигурацию. Agentgateway объединяет слой базы данных с базовой конфигурацией ConfigMap, поэтому сервер появляется вместе с маршрутами из значений Helm.

   ```sh
   curl -s http://localhost:15000/api/config/effective | jq
   ```

   Пример вывода: обратите внимание, что конфигурация сервера MCP входит в объединённую конфигурацию.

   ```json
   "mcp": {
     "targets": [
       {
         "mcp": {
           "host": "http://example.com/mcp"
         },
         "name": "persisted-target"
       }
     ]
   },
   ```

2. Перезапустите под agentgateway.

   ```sh
   kubectl rollout restart deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

   ```sh
   kubectl rollout status deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

3. Снова настройте перенаправление административного порта и убедитесь, что сервер доступен после перезапуска. Можно также обновить **MCP** > **Servers** в интерфейсе и проверить его наличие в списке.

   ```sh
   kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 15000:15000
   ```

   ```sh
   curl -s http://localhost:15000/api/config/resources | jq '.resources[].id'
   ```

   Пример вывода:

   ```txt
   "persisted-target"
   ```

### Масштабирование развёртывания {#scale-the-deployment}

Оба режима хранения поддерживают несколько подов прокси agentgateway. В режиме `readonly` каждый под читает один и тот же ConfigMap. В режиме `database` каждый под читает общий слой PostgreSQL, поэтому изменение через интерфейс достигает всех подов.

1. Добавьте значение `replicaCount` в созданный ранее файл значений и задайте нужное число подов agentgateway. Сохраните остальные значения: команда обновления передаёт весь файл, а отсутствующее значение возвращается к значению по умолчанию, что вернуло бы релиз в режим хранения только для чтения.

   ```yaml
   replicaCount: 3
   mode: database
   database:
     postgres:
       url: postgres://agw:${POSTGRES_PASSWORD}@postgres.{{< reuse "agw-docs/snippets/namespace.md" >}}.svc.cluster.local:5432/agw
   extraEnv:
   - name: POSTGRES_PASSWORD
     valueFrom:
       secretKeyRef:
         name: agentgateway-postgres
         key: POSTGRES_PASSWORD
   config:
     gateways:
       default:
         port: 4000
     llm:
       providers: []
       models: []
       virtualModels: []
     mcp:
       targets: []
     routes:
     - matches:
       - path:
           pathPrefix: /
       backends:
       - host: httpbin.httpbin.svc.cluster.local:8000
   ```

2. Обновите релиз с вашим файлом значений.

   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

3. Убедитесь, что развёртывание масштабировано до трёх подов agentgateway.

   ```sh
   kubectl get pods -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     -l app.kubernetes.io/name={{< reuse "agw-docs/standalone/helm-standalone-chart-name.md" >}}
   ```

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
## Управление сохранёнными ресурсами через agctl {#agctl}

Через `agctl standalone` можно выполнять те же операции с ресурсами, что и в примерах API на этой странице. [Установите agctl]({{< link-hextra path="/documentation/operations/agctl/" >}}) и [подключите его]({{< link-hextra path="/documentation/operations/config-resources/#connect" >}}) к адресу API вашей установки. Для Helm оставьте перенаправление административного порта работающим.

1. Создайте ресурс цели MCP. Замените хост из примера URL вашего сервера MCP.

   ```sh
   cat <<'EOF' > target.yaml
   kind: mcp.target
   value:
     name: cli-target
     mcp:
       host: http://example.com/mcp
   EOF
   agctl standalone apply -f target.yaml
   ```

2. Проверьте сохранённый ресурс.

   ```sh
   agctl standalone get mcp.target cli-target -o yaml
   ```

3. После тестирования удалите цель.

   ```sh
   agctl standalone delete mcp.target cli-target
   ```

О месте записи CLI и выводимых им ресурсах в каждом режиме хранения см. [Поведение хранилища]({{< link-hextra path="/documentation/operations/config-resources/#storage-behavior" >}}).
{{< /version >}}

## Очистка {#cleanup}

{{< reuse "agw-docs/snippets/cleanup.md" >}}

{{< tabs >}}
{{% tab name="Бинарный файл и Docker" %}}
1. Удалите созданную цель MCP.

   ```sh
   curl -s -X DELETE http://localhost:15000/api/config/resources/mcp.target/persisted-target
   ```

2. Удалите поле `storage` из файла конфигурации и перезапустите agentgateway, чтобы вернуться к режиму `file` по умолчанию.
{{% /tab %}}
{{% tab name="Helm" %}}
1. Удалите созданную цель MCP.

   ```sh
   kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 15000:15000
   ```

   ```sh
   curl -s -X DELETE http://localhost:15000/api/config/resources/mcp.target/persisted-target
   ```

2. Верните релиз в режим хранения только для чтения.

   ```sh
   helm upgrade -i {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
     --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}} \
     --set mode=readonly
   ```

3. Удалите PostgreSQL, его данные и Secret.

   ```sh
   kubectl delete deploy/postgres svc/postgres pvc/postgres-data secret/agentgateway-postgres \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```
{{% /tab %}}
{{< /tabs >}}
