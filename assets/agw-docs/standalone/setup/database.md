## Обзор {#about}

Agentgateway читает файл конфигурации при запуске, и одного этого файла достаточно для маршрутизации трафика. Некоторым возможностям также нужна база данных. Они хранят разные сведения: файл описывает поведение прокси, а база данных — данные, накапливаемые во время работы, например запись для каждого запроса LLM.

База данных задаётся полем `config.database` файла конфигурации. Оно находится в разделе `config`, поэтому agentgateway применяет его только при запуске: изменение вступает в силу после перезапуска.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  database:
    url: sqlite://./data.db
gateways:
  default:
    port: 4000
ui:
  gateways: default
```

### Возможности, требующие базы данных {#features-that-need-a-database}

Прокси может маршрутизировать трафик без базы данных, поэтому сценарии обработки трафика работают по умолчанию.

Следующие возможности не работают без базы данных. После её настройки они используют общую базу.

| Возможность | Описание | Поведение без базы данных |
| --- | --- | --- |
| Аналитика и журналы LLM | Веб-интерфейс показывает **Analytics** и **Logs** для запросов LLM. Остальной трафик прокси, например HTTP-запросы к сервисам бэкенда, в них не отображается. Страница **Analytics** также показывает расходы. Для вывода расходов в долларах, помимо числа токенов и вызовов, добавьте к базе данных [каталог стоимости моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}). Элементы управления описаны в разделе [Панель расходов]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/" >}}). | Agentgateway запускается, но каждая из этих страниц показывает ошибку, а административный API возвращает `500`. {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}}Сообщение об ошибке — `request log database is not configured`.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}}Сообщение об ошибке — `request log storage is not running (disabled, or no database configured)`.{{< /version >}} |
| [Хранение конфигурации `hybrid`]({{< link-hextra path="/documentation/setup/storage/" >}}) | При включении гибридный режим сохраняет изменения конфигурации agentgateway из интерфейса в базе данных. | Agentgateway не запускается: `config.storage.mode=hybrid requires config.database.url`. |
| [Бюджеты ключей API LLM]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/" >}}) | Позволяют отслеживать расходы LLM с сохранением данных после перезапусков | Agentgateway не запускается: `API key budgets require config.database to be configured`. |

### База данных журналов доступа {#access-logging-database}

Чтобы хранить журналы запросов отдельно от остальных данных, можно задать поле `config.logging.database`. Тогда agentgateway записывает журналы запросов в базу `config.logging.database`, а для остальных возможностей использует `config.database`.

Подробнее см. [Хранение журналов в базе данных]({{< link path="/documentation/observability/access-logs/database/" >}}).

> [!IMPORTANT]
> Поле `config.logging.database` относится только к журналам запросов. Оно не обеспечивает хранение `hybrid` или бюджеты ключей API: обе возможности используют основную базу данных. Если настроить одну из них только с `config.logging.database`, agentgateway не запустится с ошибкой из предыдущей таблицы.

### Выбор СУБД {#choose-a-database-backend}

Agentgateway выбирает СУБД по URL. URL, начинающийся с `postgres://` или `postgresql://`, означает PostgreSQL. Любое другое значение — файл базы данных SQLite.

| СУБД | Пример URL | Когда использовать |
| --- | --- | --- |
| SQLite | `sqlite://./data.db` | Один экземпляр agentgateway без внешнего сервиса. |
| PostgreSQL | `postgres://user:password@host:5432/dbname` | Несколько реплик или необходимость хранить данные дольше срока жизни экземпляра. |

SQLite записывает данные в файл, поэтому agentgateway нужен доступный для записи каталог. PostgreSQL требует доступного сервера и пользователя с правом создания таблиц.

> [!WARNING]
> Не направляйте несколько экземпляров agentgateway на один файл SQLite. Выделите каждому свой файл либо используйте PostgreSQL. При отдельном файле для каждого экземпляра страница **Analytics** показывает трафик подключённого экземпляра, а не всего развёртывания.

{{% version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" %}}
#### Шифрование соединений PostgreSQL с TLS {#postgres-tls}

Для управления TLS PostgreSQL добавьте параметр `sslmode` к URL. По умолчанию agentgateway шифрует соединение, если сервер поддерживает TLS, но не проверяет его сертификат. Для проверки сертификата и имени хоста задайте `sslmode=verify-full`. Тогда agentgateway проверяет сертификат по доверенным корневым сертификатам операционной системы. Для сертификата от частного центра сертификации (CA) также задайте `sslrootcert` как путь к сертификату CA. Иначе agentgateway не запустится с ошибкой `invalid peer certificate: UnknownIssuer`.

```txt
postgres://user:password@host:5432/dbname?sslmode=verify-full&sslrootcert=/config/ca.crt
```
{{% /version %}}

## Перед началом работы {#before-you-begin}

[Установите agentgateway]({{< link-hextra path="/documentation/setup/install/" >}}) как исполняемый файл, контейнер Docker или Deployment Kubernetes через Helm.

## Бинарный файл и Docker {#binary-docker}

При установке исполняемого файла или Docker agentgateway записывает файл SQLite в контролируемый вами каталог, поэтому отдельный сервис не нужен.

### Использование сгенерированной базы данных {#generated}

При запуске agentgateway без файла конфигурации сгенерированная конфигурация уже задаёт SQLite, поэтому дополнительные шаги не нужны. Бинарный файл записывает оба файла в каталог пользовательской конфигурации, а контейнер — в каталог, подключённый по пути `/config`.

1. Запустите agentgateway без файла конфигурации.

   {{< tabs >}}
   {{% tab name="Бинарный файл" %}}
   ```sh
   agentgateway
   ```
   {{% /tab %}}
   {{% tab name="Docker" %}}
   ```sh
   mkdir agentgateway-config
   docker run -d \
     --name agentgateway \
     --user "$(id -u):$(id -g)" \
     -v "$PWD/agentgateway-config:/config" \
     -p 4000:4000 \
     {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}}
   ```
   {{% /tab %}}
   {{< /tabs >}}

2. Просмотрите сгенерированную конфигурацию. Поле `config.database.url` указывает на файл SQLite рядом с файлом конфигурации. Следующий пример — файл, создаваемый контейнером. Бинарный файл генерирует такой же файл с абсолютным путём каталога пользовательской конфигурации в URL.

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

Поскольку сгенерированная конфигурация подключает интерфейс к шлюзу `default`, страница **Analytics** доступна на порту шлюза, например <http://localhost:4000/ui/llm/analytics>. Раздела `llm` в ней ещё нет, поэтому **LLM** появляется в навигации только после добавления модели.

### Добавление базы данных в собственный файл конфигурации {#own-file}

В самостоятельно написанном файле базы данных нет, пока вы её не добавите. Добавьте поле `config.database` и перезапустите agentgateway.

1. Добавьте поле `config.database.url` в файл конфигурации.

   {{< tabs >}}
   {{% tab name="Бинарный файл" %}}
   Путь задаётся относительно каталога, из которого запускается agentgateway.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     database:
       url: sqlite://./data.db
   gateways:
     default:
       port: 4000
   ui:
     gateways: default
   llm:
     models:
     - name: gpt-4o-mini
       provider: openAI
       params:
         model: gpt-4o-mini
         apiKey: "$OPENAI_API_KEY"
   ```
   {{% /tab %}}
   {{% tab name="Docker" %}}
   Направьте URL на каталог, подключаемый в контейнер. В примере используется путь `/data`: подключение одного файла конфигурации не оставляет доступного для записи каталога для SQLite.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     database:
       url: sqlite:///data/data.db
   gateways:
     default:
       port: 4000
   ui:
     gateways: default
   llm:
     models:
     - name: gpt-4o-mini
       provider: openAI
       params:
         model: gpt-4o-mini
         apiKey: "$OPENAI_API_KEY"
   ```
   {{% /tab %}}
   {{< /tabs >}}

2. Перезапустите agentgateway с обновлённым файлом.

   {{< tabs >}}
   {{% tab name="Бинарный файл" %}}
   Остановите текущий процесс, например сочетанием `ctrl+c`, и запустите снова.

   ```sh
   agentgateway -f config.yaml
   ```
   {{% /tab %}}
   {{% tab name="Docker" %}}
   Подключите файл конфигурации и доступный для записи каталог базы данных.

   ```sh
   mkdir -p data
   docker rm -f agentgateway
   docker run -d \
     --name agentgateway \
     --user "$(id -u):$(id -g)" \
     -v "$PWD/config.yaml:/config.yaml" \
     -v "$PWD/data:/data" \
     -p 4000:4000 \
     {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}} \
     -f /config.yaml
   ```
   {{% /tab %}}
   {{< /tabs >}}

> [!IMPORTANT]
> Если agentgateway не может создать файл SQLite, процесс завершается с `failed to initialize request log database`. В контейнере это обычно означает, что каталог из URL не подключён или подключён только для чтения. Направьте URL на доступный agentgateway для записи каталог и подключите его в контейнер.

## Helm {#helm}

Чарт Helm монтирует конфигурацию как ConfigMap только для чтения. Чарт не устанавливает базу данных. Без базы данных страницы **Analytics** и **Logs** показывают ошибку. {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}}Сообщение об ошибке — `request log database is not configured`.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x" >}}Сообщение об ошибке — `request log storage is not running (disabled, or no database configured)`.{{< /version >}}

Для новой установки следуйте разделу [Настройка базы данных]({{< link-hextra path="/documentation/setup/install/helm/#database" >}}) руководства по установке через Helm.

Для существующей установки выберите один из вариантов.

| Вариант | Режим хранения | Когда использовать |
| --- | --- | --- |
| [SQLite на томе](#helm-sqlite) | Режим чарта `readonly` по умолчанию | Нужны страницы **Analytics** и **Logs**, а значения Helm остаются единственным источником конфигурации. |
| [PostgreSQL в режиме базы данных](#helm-postgres) | Режим чарта `database` | Также нужно сохранять изменения конфигурации через интерфейс либо используется несколько реплик. |

### Добавление SQLite на томе {#helm-sqlite}

В режиме `readonly` по умолчанию чарт задаёт только режим хранения, поэтому поле `config.database` из значений Helm попадает в ConfigMap без изменений. SQLite нужен доступный для записи каталог, а контейнер прокси работает с корневой файловой системой только для чтения, поэтому подключите том для файла базы данных.

> [!NOTE]
> Собственное значение чарта `config` указывает не задавать `config.storage` и `config.database` вручную. Ограничение относится к режиму `database`, где чарт выводит оба поля из `mode` и `database.postgres.url` и перезаписывает заданное вами. В режиме `readonly` чарт задаёт только `config.storage`, поэтому значение `config.database` сохраняется.

1. Создайте файл значений с URL базы данных и подключением тома для неё.

   ```yaml
   cat <<'EOF' > values.yaml
   mode: readonly
   config:
     config:
       database:
         url: sqlite:///data/data.db
     gateways:
       default:
         port: 4000
     llm:
       models: []
     mcp:
       targets: []
     ui: {}
   extraVolumes:
   - name: agw-data
     emptyDir: {}
   extraVolumeMounts:
   - name: agw-data
     mountPath: /data
   EOF
   ```

   {{< reuse "agw-docs/snippets/review-table.md" >}}

   | Параметр | Описание |
   | --- | --- |
   | `config.config.database.url` | Поле agentgateway `config.database.url`. Внешнее значение `config` содержит весь файл конфигурации, поэтому раздел agentgateway `config` вложен в него. |
   | `extraVolumes` и `extraVolumeMounts` | Доступный для записи каталог файла SQLite. Контейнер прокси подключает ConfigMap только для чтения и работает с корневой файловой системой только для чтения, поэтому запись по другим путям невозможна. |

   > [!WARNING]
   > Том `emptyDir` существует только в течение жизни пода. При перезапуске пода данные журналов запросов теряются. Для сохранения данных используйте PersistentVolumeClaim для тома либо [PostgreSQL](#helm-postgres).

2. Обновите релиз с вашим файлом значений.

   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

3. Убедитесь, что чарт записал базу данных в ConfigMap.

   ```sh
   kubectl get configmap {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}-config \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}} -o jsonpath='{.data.config\.yaml}'
   ```

   Пример вывода:

   ```yaml
   config:
     database:
       url: sqlite:///data/data.db
     storage:
       mode: file
   gateways:
     default:
       port: 4000
   llm:
     models: []
   mcp:
     targets: []
   ui: {}
   ```

> [!NOTE]
> Этот вариант предоставляет базу данных страницам **Analytics** и **Logs**, но не разрешает запись через интерфейс. ConfigMap остаётся доступным только для чтения, поэтому сохранение по-прежнему завершается ошибкой. О разрешении записи см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).

### Добавление PostgreSQL в режиме базы данных {#helm-postgres}

Режим чарта `database` задаёт `config.database.url` и `config.storage.mode: hybrid` за вас. Один экземпляр PostgreSQL обслуживает журнал запросов, дополнительный слой конфигурации и бюджеты ключей API.{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}} Если ключ сессий MCP не задан, agentgateway также генерирует его и сохраняет в таблице `agw_config_resources`. Тогда все реплики шифруют идентификаторы сессий одним ключом. Подробнее см. [Ключ сессии]({{< link-hextra path="/integrations/mcp/servers/http/#session-key" >}}).{{< /version >}}

Разверните PostgreSQL в пространстве имён релиза agentgateway. Для рабочей среды используйте управляемый сервис PostgreSQL или оператор с резервным копированием и переключением при отказе. Следующие шаги позволяют развернуть один тестовый экземпляр.

{{< reuse "agw-docs/standalone/helm-postgres-deploy.md" >}}

Затем переключите релиз в режим `database`.

1. Создайте файл значений с режимом, URL подключения и переменной окружения пароля.

   Значение `extraEnv` загружает `POSTGRES_PASSWORD` из Secret. При запуске прокси заменяет `${POSTGRES_PASSWORD}` в URL значением этой переменной окружения. ConfigMap содержит ссылку, а не пароль.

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
       models: []
     mcp:
       targets: []
     ui: {}
   EOF
   ```

   > [!NOTE]
   > Не задавайте `config.config.database` в режиме `database`. Чарт выводит поле из значений `mode` и `database.postgres.url` и перезаписывает вручную заданное значение.

2. Обновите релиз с вашим файлом значений.

   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

3. Проверьте наличие таблиц. Agentgateway создаёт их при первом запуске.

   ```sh
   kubectl exec -n {{< reuse "agw-docs/snippets/namespace.md" >}} deploy/postgres \
     -- psql -U agw -d agw -c '\dt'
   ```

   Ожидаются следующие таблицы, включая `request_logs` для журналов LLM и `agw_config_resources` для изменений конфигурации через интерфейс:

   ```txt
                          List of relations
    Schema |                 Name                 | Type  | Owner
   --------+--------------------------------------+-------+-------
    public | _agentgateway_request_log_migrations | table | agw
    public | agw_config_resources                 | table | agw
    public | budget_usage                         | table | agw
    public | request_log_payloads                 | table | agw
    public | request_logs                         | table | agw
   (5 rows)
   ```

## Проверка записи запросов agentgateway {#verify}

Agentgateway записывает только запросы LLM, поэтому для проверки базы данных отправьте запрос к модели LLM. Для этих шагов нужна хотя бы одна модель в разделе `llm` конфигурации. О её добавлении см. [Быстрый старт с LLM]({{< link-hextra path="/documentation/quickstart/llm/" >}}).

1. Обеспечьте доступ к порту шлюза и административному адресу с вашей машины.

   {{< tabs >}}
   {{% tab name="Бинарный файл и Docker" %}}
   Оба адреса уже локальные. Шлюз слушает порт 4000, административный интерфейс — порт 15000.
   {{% /tab %}}
   {{% tab name="Перенаправление порта для Helm" %}}
   ```sh
   kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 4000:4000 15000:15000
   ```
   {{% /tab %}}
   {{< /tabs >}}

2. Отправьте запрос к модели LLM через agentgateway.

   ```sh
   curl -s http://localhost:4000/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{
       "model": "gpt-4o-mini",
       "messages": [{"role": "user", "content": "Say hello in one sentence."}]
     }' | jq .
   ```

3. Просмотрите журнал запросов. Административный API доступен там же, где интерфейс: используйте административный адрес или порт шлюза с интерфейсом. Подробнее см. [Запуск интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}).

   ```sh
   curl -s -X POST http://localhost:15000/api/logs/search \
     -H 'Content-Type: application/json' -d '{}' | jq .
   ```

   Пример вывода: для каждого запроса agentgateway записывает модель, число токенов и длительность.

   ```json
   {
     "logs": [
       {
         "id": "01a03f23-f49e-7b31-90f8-0ba440d7c8fa",
         "startedAt": "2026-08-26T17:35:09.010434Z",
         "completedAt": "2026-08-26T17:35:16.123561Z",
         "durationMs": 7113,
         "httpStatus": 200,
         "genAi": {
           "operationName": "chat",
           "providerName": "openai",
           "requestModel": "gpt-4o-mini",
           "responseModel": "gpt-4o-mini-2024-07-18"
         },
         "usage": {"inputTokens": 14, "outputTokens": 5, "totalTokens": 19}
       }
     ],
     "nextCursor": null
   }
   ```

4. Откройте страницу **LLM** > **Analytics** в интерфейсе, например <http://localhost:15000/ui/llm/analytics>. Запрос появится на диаграмме и в детализации. Элементы управления описаны в разделе [Панель стоимости]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/" >}}).

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
## Проверка журналирования в базе данных через agctl {#agctl}

После отправки запроса LLM в разделе [Проверка записи запросов agentgateway](#verify) используйте agctl для проверки сохранения запроса. Сначала [установите agctl и подключите его к шлюзу]({{< link-hextra path="/documentation/operations/config-resources/#connect" >}}). При установке через Helm оставьте перенаправление административного порта работающим.

1. Выведите сохранённые запросы.

   ```sh
   agctl standalone logs --limit 10
   ```

   Пример вывода:

   ```text
   TIME                 STATUS  DURATION  PROVIDER  MODEL        TOKENS(IN/OUT)  COST       ID
   2026-10-20 15:57:26  200     26ms      openai    gpt-4o-mini  10/9            $0.000007  01a15ae3-e0db-7096-9132-9f7b45a0238a
   ```

2. Получите сводку сохранённого трафика.

   ```sh
   agctl standalone analytics --since 1h
   ```

   Пример вывода:

   ```text
   REQUESTS  ERRORS  TOKENS  COST       AVG TTFT  TOK/S  CACHE HIT
   1         0       19      $0.000007  -         -      0.0%
   ```

Agentgateway записывает данные асинхронно. Пустой результат может означать, что запрос ещё не сохранён. Если CLI сообщает об отсутствии настроенной базы данных, подключите её к шлюзу и перезапустите его, как описано выше. О фильтрах и деталях запросов см. [Просмотр журналов запросов LLM через agctl]({{< link-hextra path="/documentation/observability/access-logs/view/#cli" >}}).
{{< /version >}}

<!--TODO troubleshooting

## Устранение неполадок {#troubleshooting}

### Страница Analytics сообщает, что база данных не настроена {#troubleshoot-not-configured}

**Что происходит**

Страница **Analytics** и журнал запросов показывают ошибку, а административный API возвращает `500` со следующим сообщением.

```txt
"request log database is not configured"
```

**Причина**

В загруженной конфигурации нет поля `config.database` и поля `config.logging.database`. В установке через Helm оба отсутствуют по умолчанию. В самостоятельно написанном файле их тоже нет, пока вы не добавите одно из них.

**Как исправить**

Добавьте базу данных для вашего способа установки и перезапустите agentgateway. См. [Бинарный файл и Docker](#binary-docker) или [Helm](#helm). Чтобы проверить загруженную конфигурацию, просмотрите её дамп на административном адресе.

```sh
curl -s http://localhost:15000/config_dump | jq '.config.database'
```

### Страница Analytics пуста после запроса {#troubleshoot-empty}

**Что происходит**

У agentgateway есть база данных, административный API возвращает `200`, но страница **Analytics** по-прежнему не показывает данных.

**Причина**

Agentgateway записывает только запросы LLM. Запрос, проксируемый к HTTP-бэкенду, не записывается, даже если он выполнен успешно.

**Как исправить**

Отправьте запрос к модели, настроенной в разделе `llm`, и снова проверьте страницу. Шаги приведены в разделе [Проверка записи запросов agentgateway](#verify).

### Agentgateway не запускается {#troubleshoot-startup}

**Что происходит**

Процесс завершается, а журналы сообщают одну из следующих ошибок.

```txt
failed to initialize request log database	err=failed to connect sqlite database
```

```txt
Error: config.storage.mode=hybrid requires config.database.url
```

```txt
Error: API key budgets require config.database to be configured
```

**Причина**

Первая ошибка означает, что agentgateway не может создать файл SQLite, чаще всего из-за отсутствующего или недоступного для записи каталога в URL. Другие две ошибки означают, что возможность, требующая `config.database`, настроена без него.

**Как исправить**

При ошибке SQLite направьте URL на доступный agentgateway для записи каталог. В контейнере подключите его. В Helm добавьте том, описанный в разделе [Добавление SQLite на томе](#helm-sqlite). Для остальных двух ошибок добавьте поле `config.database.url`. Помните, что `config.logging.database` не обеспечивает хранение `hybrid` или бюджеты ключей API: обе возможности используют основную базу данных.

Чтобы проверить файл конфигурации перед запуском agentgateway, выполните его валидацию.

```sh
agentgateway --validate-only -f config.yaml
```

Пример вывода:

```txt
Configuration is valid!
```

-->

## Следующие шаги {#next-steps}

* [Выберите место хранения конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}), чтобы интерфейс мог сохранять изменения.
* [Просмотрите расходы LLM на панели стоимости]({{< link-hextra path="/documentation/llm/cost-controls/dashboard/" >}}).
* [Задайте бюджеты ключей API]({{< link-hextra path="/documentation/llm/cost-controls/budget-limits/" >}}), сохраняемые после перезапусков.
* [Изучите данные, сохраняемые agentgateway]({{< link-hextra path="/documentation/observability/access-logs/database/" >}}) в каждой записи журнала запросов.
