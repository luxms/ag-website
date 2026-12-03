Управляйте ресурсами agentgateway, например ключами API, во время работы через API ресурсов конфигурации без перезапуска прокси.{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}} Используйте `agctl standalone` из командной строки либо обращайтесь к API напрямую.{{< /version >}}

## Обзор {#about}

Agentgateway предоставляет API для чтения и записи ресурсов конфигурации во время работы: виртуальных ключей API, моделей, маршрутов и политик. Интерфейс вызывает тот же API, поэтому ключи можно создавать, обновлять и отзывать скриптом вместо браузера. О размещении интерфейса и API см. [Запуск интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}).

API ресурсов конфигурации доступен везде, где доступен интерфейс; административный адрес всегда сохраняет его копию.

Параметр `config.storage.mode` определяет, где сохраняется ресурс и возвращает ли его API при запросе списка. {{< version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}В режиме `file` agentgateway записывает ресурс в файл конфигурации, а запрос списка возвращает пустой массив. В режиме `hybrid` agentgateway сохраняет ресурс в базе данных и возвращает его в списке.{{< /version >}}{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}В режиме `file` agentgateway записывает ресурс в файл конфигурации, а запрос списка возвращает ресурсы из этого файла. В режиме `hybrid` agentgateway сохраняет ресурс в базе данных, а запрос списка возвращает {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}только ресурсы из базы данных. Ресурсы базового файла в список не входят.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}ресурсы из базового файла и базы данных.{{< /version >}}{{< /version >}} О режимах, содержимом базы данных и различиях между способами установки см. раздел [Режимы хранения]({{< link-hextra path="/documentation/setup/storage/" >}}).

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
{{< reuse "agw-docs/snippets/standalone-hybrid-env-expansion.md" >}}
{{< /version >}}

Далее используется режим `hybrid`, поддерживающий весь набор операций.

> [!WARNING]
> Административный адрес (по умолчанию `127.0.0.1:15000`) **не имеет аутентификации**. Любой, кто имеет к нему доступ, может читать список, создавать, обновлять и удалять ключи. Сохраняйте привязку к localhost по умолчанию и никогда не открывайте его извне.

> [!NOTE]
> Размещение интерфейса на шлюзе с политикой `oidc`, как в разделе [Защита интерфейса]({{< link-hextra path="/documentation/setup/ui/secure-ui/" >}}), защищает только интерфейс на порту этого шлюза. Административный адрес продолжает предоставлять API без аутентификации. Его защитой остаётся сетевая изоляция.

## Перед началом работы {#before-you-begin}

1. Задайте `config.storage.mode` равным `hybrid` и укажите базу данных в `config.database.url`. URL `sqlite://` создаёт файл автоматически; URL `postgres://` также поддерживается. Подробнее см. [База данных]({{< link-hextra path="/documentation/setup/database/" >}}).
2. Добавьте политику `apiKey` в `llm.policies`. Agentgateway объединяет ключи из базы с этой политикой, поэтому она должна существовать до создания ключа. Задайте `keys` пустым массивом для отсутствия ключей в файле. Без политики создание возвращает `409` с сообщением `DB-backed API keys require llm.policies.apiKey`.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     adminAddr: "127.0.0.1:15000"
     storage:
       mode: hybrid
     database:
       url: "sqlite://./agentgateway.db"
   llm:
     policies:
       apiKey:
         mode: strict
         keys: []
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   ```

3. Проверьте конфигурацию и запустите agentgateway.

   ```sh
   agentgateway --validate-only -f config.yaml
   agentgateway -f config.yaml
   ```

Об аутентификации по ключу API и полях политики `apiKey` см. [Виртуальные ключи]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys" >}}).

## Типы ресурсов {#resource-kinds}

Тип ресурса записывается с точками, например `llm.apiKey`. Простое имя, например `apiKey`, возвращает `unsupported config resource kind: apiKey`.

Agentgateway поддерживает только следующие типы ресурсов.

| Раздел конфигурации | Типы ресурсов |
| -- | -- |
| Каталог моделей | `modelCatalog` |
| LLM | `llm.provider`, `llm.model`, `llm.virtualModel`, `llm.apiKey`, `llm.policy`{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}, `llm.settings`{{< /version >}} |
| MCP | `mcp.target`, `mcp.policy`, `mcp.settings` |
| Трафик | `traffic.gateway`, `traffic.route`, `traffic.tcpRoute` |
| Интерфейс | `ui.policy` |{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
| Входящие соединения | `frontend.policy` |{{< /version >}}

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
Каждый тип соответствует разделу верхнего уровня. Например, `mcp.target` управляет записями `mcp.targets`. Цель MCP, встроенная в `routes[].backends`, относится к содержащему её ресурсу `traffic.route`. Аналогично встроенные политики моделей и маршрутов относятся к содержащему их ресурсу.

{{< version exclude-if="1.5.x,1.6.x,1.7.x" >}}
В режиме `hybrid` ресурс `llm.policy` может создать `llm.policies` в объединённой конфигурации, даже если базовый файл не содержит раздел `llm` или ресурс `llm.settings`.
{{< /version >}}

Типы `llm.settings` и `mcp.settings` содержат по одному ресурсу с ID `default`, задающему поля верхнего уровня своего раздела. Допустимые поля:

* `llm.settings`: `gateways`, `port` и `tls`.
* `mcp.settings`: `gateways`, `port`, `statefulMode`, `prefixMode`, `failureMode`, `sseKeepAlive`, `dnsRebindingProtection` и `server`.

Запись с любым другим полем возвращает `400` с сообщением, например `mcp.settings/default contains unsupported field: <field>`.

В режиме `hybrid` поле настроек, заданное в файле, принадлежит файлу. Попытка изменить его возвращает `409`, например `file-owned mcp.settings/default field cannot be updated in hybrid mode: statefulMode`. Повторная запись того же значения успешна; agentgateway убирает поле из сохранённого ресурса.

Конфликт возможен и в обратном порядке. Если сохранить поле через интерфейс или API, а затем добавить его в файл, agentgateway сообщает `config resource mcp.settings/default field <field> conflicts with file-owned configuration` при объединении файла и сохранённых ресурсов. Удалите поле либо из файла, либо из сохранённого ресурса.

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
### Схема ресурсов конфигурации {#config-resource-schema}

Допустимую структуру JSON для каждого типа ресурса можно найти в [схеме конфигурации]({{< reuse "agw-docs/snippets/schema.md" >}}). Типы определены в разделе `$defs` под своими именами, например `$defs/mcp.target`. Для ресурсов политик выберите вариант схемы, заголовок которого соответствует идентификатору ресурса, например `cors` или `mcpAuthorization`.

### Ресурсы эндпоинтов MCP {#mcp-endpoint-resources}

Список `mcp.endpoints` позволяет обслуживать цели MCP по нескольким путям. У каждого эндпоинта есть собственные `path`, `targets` и `policies`. Он может переопределять параметры MCP верхнего уровня. Цели из `mcp.targets` остаются на эндпоинте по умолчанию `/mcp`. Эндпоинты используют ту же привязку к шлюзу, что и раздел `mcp`. Для `mcp.endpoints` требуется `mcp.gateways`. Этот список нельзя использовать с `mcp.port`. Если оба поля пропущены и существует шлюз с именем `default`, раздел `mcp` привязывается к нему.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
mcp:
  gateways: [default]
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
  endpoints:
  - path: /sales/mcp
    statefulMode: stateless
    targets:
    - name: crm
      stdio:
        cmd: npx
        args: ["@modelcontextprotocol/server-everything"]
```

| Поле | Описание |
| -- | -- |
| `mcp.gateways` | Шлюзы, обслуживающие эндпоинт по умолчанию `/mcp` и все эндпоинты из `mcp.endpoints`. |
| `mcp.endpoints[].path` | Путь, по которому доступен эндпоинт. |
| `mcp.endpoints[].targets` | Цели MCP эндпоинта. |
| `mcp.endpoints[].statefulMode` | Параметр эндпоинта, переопределяющий `mcp.statefulMode` верхнего уровня. В эндпоинте также можно задать `prefixMode`, `failureMode`, `sseKeepAlive`, `dnsRebindingProtection`, `server` и `policies`. |

Путь эндпоинта должен начинаться с `/`, не может состоять из одного `/` и не должен содержать `?` или `#`. При чтении файла конфигурации завершающая косая черта удаляется, поэтому путь `/sales/mcp/` обслуживается как `/sales/mcp`. Путь не должен пересекаться с путём другого эндпоинта, `/.well-known`, `/sse` или путями веб-интерфейса и LLM на том же слушателе.

Управляйте целями, политиками и настройками отдельных эндпоинтов через API ресурсов конфигурации. Для эндпоинта по умолчанию `/mcp` указывайте идентификатор верхнего уровня. Для цели или политики конкретного эндпоинта используйте `<endpoint-path>:<name>`. Для `mcp.settings` используйте путь эндпоинта в качестве идентификатора.

| Ресурс | Идентификатор | Значение |
| -- | -- | -- |
| Цель MCP верхнего уровня | `<name>` | Цель в `mcp.targets[]`. |
| Цель MCP эндпоинта | `<endpoint-path>:<name>` | Цель в `mcp.endpoints[].targets[]` с полем `endpoint: <endpoint-path>`. |
| Политика MCP верхнего уровня | `<policy-name>` | Политика в `mcp.policies`. |
| Политика MCP эндпоинта | `<endpoint-path>:<policy-name>` | Политика в `mcp.endpoints[].policies`. |
| Настройки MCP верхнего уровня | `default` | Поля верхнего уровня, допустимые для типа `mcp.settings`. |
| Настройки MCP эндпоинта | `<endpoint-path>` | Поля эндпоинта `statefulMode`, `prefixMode`, `failureMode`, `sseKeepAlive`, `dnsRebindingProtection` и `server` с полем `endpoint: <endpoint-path>`. В эндпоинте нельзя задавать `gateways` или `port`. |

Например, ресурс `mcp.target` со значением `{"name": "crm", "endpoint": "/sales/mcp", ...}` имеет идентификатор `/sales/mcp:crm` и записывает цель `crm` в эндпоинт `/sales/mcp`. При записи ресурса, относящегося к эндпоинту, соответствующая запись в `mcp.endpoints[]` создаётся при необходимости. В ресурсе значение `endpoint` должно начинаться с `/` и не должно заканчиваться на `/`. В противном случае запрос записи возвращает `400`.
{{< /version >}}

## Управление ресурсами через agctl {#agctl}

Используйте `agctl standalone` для получения списков, применения и удаления ресурсов из командной строки. CLI вызывает тот же API, что и примеры `curl` в разделе [Управление ключами API](#manage-api-keys). Сначала [установите agctl]({{< link-hextra path="/documentation/operations/agctl/" >}}) той же версии, что и шлюз.

### Подключение к шлюзу {#connect}

По умолчанию `agctl standalone` подключается к `http://localhost:15000` — стандартному административному адресу. Для другого адреса API используйте флаг `--address`. Например, сгенерированная конфигурация Docker предоставляет интерфейс и API на опубликованном порту шлюза `4000`.

```sh
agctl standalone --address http://localhost:4000 get all
```

Используйте базовый URL сервера без `/ui` и `/api`. Для Helm [настройте перенаправление административного порта]({{< link-hextra path="/documentation/setup/storage/#helm" >}}) до запуска CLI.

> [!TIP]
> Чтобы повторно использовать адрес в командах, задайте `AGCTL_STANDALONE_ADDRESS`.
>
> ```sh
> export AGCTL_STANDALONE_ADDRESS=http://localhost:15000
> agctl standalone get all
> ```

#### Сохранение профилей подключения {#save-connection-profiles}

Используйте именованные профили для нескольких автономных шлюзов. CLI читает файл из `$AGCTL_CONFIG`. Если переменная не задана, используется `agctl/config.yaml` в каталоге пользовательской конфигурации ОС. В Linux это обычно `~/.config/agctl/config.yaml`, в macOS — `~/Library/Application Support/agctl/config.yaml`.

1. Создайте файл конфигурации CLI. Он отделён от файла конфигурации agentgateway.

   ```sh
   cat <<'EOF' > agctl.yaml
   current: local
   gateways:
     local:
       url: http://localhost:15000
     container:
       url: http://localhost:4000
   EOF
   export AGCTL_CONFIG="$PWD/agctl.yaml"
   ```

2. Выберите профиль флагом `--gateway`. Флаг указывает профиль подключения CLI, а не ресурс шлюза трафика или Gateway Kubernetes.

   ```sh
   agctl standalone --gateway local get all
   ```

CLI выбирает адрес в порядке: `--gateway`, `--address`, `AGCTL_STANDALONE_ADDRESS`, текущий профиль, затем `http://localhost:15000`. Флаги `--gateway` и `--address` нельзя сочетать.

Для API с аутентификацией настройте плагин учётных данных `exec` в профиле. Он использует схему Kubernetes exec credential и предоставляет данные для каждого HTTP-запроса. Политика API должна принимать их. Браузерная сессия не аутентифицирует CLI. Пример профиля см. в [справочнике `agctl standalone`]({{< link-hextra path="/reference/agctl/agctl-standalone/" >}}), политики API — в разделе [Защита интерфейса]({{< link-hextra path="/documentation/setup/ui/secure-ui/" >}}).

### Поведение хранилища {#storage-behavior}

CLI следует настройке `config.storage.mode` шлюза.

| Режим | Что перечисляет `get` | Куда записывают `apply`, `delete` и `keys create` |
| -- | -- | -- |
| `file` | Ресурсы локального файла конфигурации. | В файл конфигурации, который должен быть доступен для записи. Agentgateway перезагружает изменения. |
| `hybrid` | {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}Ресурсы из базы данных. Ресурсы базового файла в список не входят.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}Ресурсы из базового файла и базы данных.{{< /version >}} | База данных. Ресурсы, определённые в базовом файле, остаются в этом файле. Agentgateway может отклонить запись, которая с ними конфликтует. |
| `readOnly` | Ресурсы локального файла конфигурации. | Никуда. Agentgateway отклоняет запись со статусом `403`. |

Автономный Helm-чарт по умолчанию использует режим `readonly` с ConfigMap, недоступным прокси для записи. Для управления ресурсами через CLI используйте режим чарта `database`. Настройка и правила владения описаны в разделе [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).

Команда `get all` выводит список ресурсов. Он не является полной резервной копией конфигурации. В режиме `file` список не включает общие настройки и каталог моделей.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} Исключение — типы `llm.settings` и `mcp.settings`. Для каждого из них `get all` выводит поля, заданные в файле конфигурации. Для `mcp.settings` команда также выводит каждый эндпоинт из `mcp.endpoints`, где задан собственный параметр, например `statefulMode`.{{< /version >}}{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} В режиме `hybrid` список не включает ресурсы базового файла.{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} В режиме `hybrid` список включает ресурсы базового файла с теми же исключениями, что и в режиме `file`.{{< /version >}} Параметры запуска и устаревшая конфигурация `binds` не являются ресурсами CLI. Объединённую конфигурацию можно получить через эндпоинт `/api/config/effective`. О конфигурации, которую фактически загрузил прокси, см. раздел [Просмотр конфигурации]({{< link-hextra path="/documentation/operations/inspect-config/" >}}).

### Получение списка ресурсов {#list-resources}

Используйте `get` для просмотра ресурсов API. Для сужения результата добавьте тип, затем имя или ID ресурса. Для структурированного вывода добавьте `-o yaml` или `-o json`. CLI принимает единственное и множественное число типа, например `llm.model` и `llm.models`.

```sh
agctl standalone get all
agctl standalone get llm.apiKey
agctl standalone get llm.apiKey <name-or-id> -o yaml
```

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
В выводе JSON и YAML для каждого ресурса, сохранённого agentgateway, указывается назначенный сервером идентификатор `uid`. Он помогает распознавать один и тот же ресурс после обновления или переименования. Если ресурс удалить и создать снова, новый ресурс получит другой `uid`. У ресурса из файла конфигурации нет `uid`.

У каждого ресурса также есть поле `source`. Для ресурса из файла конфигурации его значение равно `file`, для сохранённого agentgateway — `database`. В табличном выводе оно показано в столбце `SOURCE`. Чтобы вывести ресурсы только из одного источника, добавьте `--source file` или `--source database`.

Флаг `--no-metadata` исключает `uid` и другие поля, которыми управляет сервер: `source`, `revision`, `createdAt` и `updatedAt`. Он также исключает `id`, кроме ключей API и политик.
{{< /version >}}

### Применение ресурсов {#apply}

Применяйте документы YAML или JSON для добавления и обновления ресурсов. Каждый документ содержит `kind` и `value`. Для обновления ключа API или политики также укажите `id`. Формат отличается от полного файла конфигурации agentgateway.

1. Создайте ресурс модели. Пример использует Ollama на хосте шлюза. До отправки запросов [установите Ollama и загрузите модель]({{< link-hextra path="/integrations/llm/providers/ollama/" >}}).

   ```sh
   cat <<'EOF' > model.yaml
   kind: llm.model
   value:
     name: example-model
     provider: ollama
     params:
       model: llama3.2
   EOF
   ```

   | Поле | Описание |
   | -- | -- |
   | `kind` | Тип ресурса. |
   | `value.name` | Имя модели, запрашиваемое клиентами через agentgateway. |
   | `value.provider` | Тип провайдера или ссылка на настроенного провайдера. |
   | `value.params.model` | Имя модели, отправляемое agentgateway провайдеру. |

2. Примените ресурс к работающему шлюзу.

   ```sh
   agctl standalone apply -f model.yaml
   ```

   Пример вывода:

   ```text
   llm.model/example-model created
   ```

3. Проверьте ресурс.

   ```sh
   agctl standalone get llm.model
   ```

   Пример вывода:

   ```text
   NAME           PROVIDER  MODEL     ID
   example-model  ollama    llama3.2  example-model
   ```

Для нескольких ресурсов разделяйте документы YAML через `---`. Для чтения stdin используйте `-f -`. CLI применяет провайдеров до моделей, а политики ключей API — до ключей. Записи выполняются отдельно, поэтому при ошибке предыдущие могут остаться применёнными. Исправьте неудачный ресурс и снова примените файл.

Команда `apply` создаёт и обновляет ресурсы файла, но не удаляет отсутствующие в нём. Внутри ресурса передавайте полное `value`, которое нужно сохранить. Для удаления используйте `delete`.

### Обновление ресурса {#update}

Экспортируйте ресурс, отредактируйте значение и примените снова.

1. Экспортируйте модель без полей метаданных, которыми управляет сервер.

   {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
   ```sh
   agctl standalone get llm.model example-model -o yaml --no-metadata > model.yaml
   ```
   {{< /version >}}
   {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
   В режиме `hybrid` также добавьте `--source database`, чтобы экспорт содержал только сохранённый ресурс.

   ```sh
   agctl standalone get llm.model example-model -o yaml --no-metadata --source database > model.yaml
   ```
   {{< /version >}}

2. Отредактируйте `model.yaml`. Например, замените `value.params.model` другой моделью вашего Ollama. Сохраните `value.name`, чтобы CLI обновил ту же модель.
3. Примените изменённый ресурс.

   ```sh
   agctl standalone apply -f model.yaml
   ```

   Пример вывода:

   ```text
   llm.model/example-model updated
   ```

Флаг `--no-metadata` сохраняет ID ключей API и политик. Для хешированного ключа также сохраняйте `value.keyHash`. Неизменённые серверные метаданные ключа, например `agentgateway.dev/id`, можно отправить обратно, но менять их нельзя. Полный процесс см. в разделе [Настройка виртуальных ключей (agctl)]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/#agctl" >}}).

Изменения достигают обработки трафика асинхронно, как описано в разделе [Время распространения](#propagation-timing). Список ресурсов подтверждает сохранение, а не работоспособность маршрутизации или инференса. Для проверки отправьте запрос через шлюз.

### Удаление ресурсов {#delete}

Удаляйте ресурс по имени или ID. Если имя совпадает у нескольких, используйте ID из `get`. Сначала удаляйте зависимые ресурсы, например виртуальную модель перед целевыми моделями или маршрут перед шлюзом.

```sh
agctl standalone delete llm.model example-model
```

Пример вывода:

```text
llm.model/example-model deleted
```

Удаление несуществующего ресурса возвращает ошибку. В гибридном режиме для удаления ресурса базового файла отредактируйте файл.
{{< /version >}}

## Управление ключами API {#manage-api-keys}

Далее используется тип `llm.apiKey`. Те же конечные точки работают для всех типов предыдущей таблицы.

1. Получите список управляемых API ключей.

   ```sh
   curl -s http://127.0.0.1:15000/api/config/resources/llm.apiKey
   ```

   {{< version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
   Пример ответа в режиме `hybrid`. В режиме `file` ответ содержит только `kind`, `id` и `value`, а запрос списка возвращает пустой массив.

   ```json
   {"resources": [{
     "kind": "llm.apiKey",
     "id": "03eafb4e-4c5d-480a-a870-cdf376976430",
     "value": {
       "key": "sk-agw-8a0b7a6a…",
       "metadata": {
         "id": "03eafb4e-4c5d-480a-a870-cdf376976430",
         "name": "my-service",
         "user": "alice"
       }
     },
     "revision": 1,
     "createdAt": "2026-08-13T11:22:44.357740Z",
     "updatedAt": "2026-08-13T11:22:44.357740Z"
   }]}
   ```
   {{< /version >}}
   {{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
   Пример ответа в режиме `hybrid`. В режиме `file` ответ содержит только поля {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}`kind`, `id` и `value`{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}`kind`, `id`, `value` и `source`{{< /version >}}. Для ключа из файла без поля метаданных `agentgateway.dev/id` значение `id` определяется позицией ключа в списке, например `@index:0`.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} Поля `uid` и `source` описаны в разделе [Список ресурсов](#list-resources).{{< /version >}}

   {{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
   ```json
   {"resources": [{
     "kind": "llm.apiKey",
     "id": "30cb4228-dd1f-402e-acc4-eeab18fc81fc",
     "value": {
       "key": "sk-agw-8a0b7a6a…",
       "metadata": {
         "agentgateway.dev/createdAt": 1792525913,
         "agentgateway.dev/id": "30cb4228-dd1f-402e-acc4-eeab18fc81fc",
         "group": "engineering",
         "name": "my-service",
         "user": "alice"
       }
     },
     "revision": 1,
     "createdAt": "2026-10-20T19:51:53.830801Z",
     "updatedAt": "2026-10-20T19:51:53.830801Z"
   }]}
   ```
   {{< /version >}}
   {{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
   ```json
   {"resources": [{
     "kind": "llm.apiKey",
     "id": "12f1bdc8-1610-4542-9d2f-6d60c1a8c4b7",
     "uid": "943ef568-aa49-4637-9976-c16518f6a149",
     "value": {
       "key": "sk-agw-8a0b7a6a…",
       "metadata": {
         "agentgateway.dev/createdAt": 1796089349,
         "agentgateway.dev/id": "12f1bdc8-1610-4542-9d2f-6d60c1a8c4b7",
         "group": "engineering",
         "name": "my-service",
         "user": "alice"
       }
     },
     "source": "database",
     "revision": 1,
     "createdAt": "2026-12-01T01:42:29.614060Z",
     "updatedAt": "2026-12-01T01:42:29.614060Z"
   }]}
   ```
   {{< /version >}}
   {{< /version >}}

2. Создайте ключ запросом PUT коллекции. Тело оборачивает одну или несколько записей в массив `resources`. Agentgateway генерирует `id` и копирует его в {{< version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}`value.metadata.id`{{< /version >}}{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}поле метаданных `agentgateway.dev/id`{{< /version >}}, поэтому не отправляйте `id` самостоятельно. Запрос выполняет upsert, а не замену, сохраняя существующие ключи.

   ```sh
   curl -X PUT http://127.0.0.1:15000/api/config/resources/llm.apiKey \
     -H 'Content-Type: application/json' \
     -d '{"resources":[{"value":{
           "key":"sk-agw-<hex>",
           "metadata":{"name":"my-service","user":"alice","group":"engineering"}
         }}]}'
   ```

3. Обновите ключ запросом PUT отдельного ресурса к `/api/config/resources/llm.apiKey/{id}`. При каждом обновлении передавайте существующее значение `key`, чтобы пользователь сохранял ключ при изменении остальных полей. Пример меняет группу.

   ```sh
   curl -X PUT http://127.0.0.1:15000/api/config/resources/llm.apiKey/<id> \
     -H 'Content-Type: application/json' \
     -d '{"value":{"key":"<existing key>","metadata":{"name":"my-service","user":"alice","group":"engineering"}}}'
   ```

4. Удалите ключ. Успешное удаление возвращает `200`. Повторное удаление того же `id` возвращает `404`.

   ```sh
   curl -X DELETE http://127.0.0.1:15000/api/config/resources/llm.apiKey/<id>
   ```

## Правила обновления ключей API {#update-rules-for-api-keys}

Конечная точка обновления заменяет запись целиком, а не частично. Это определяет следующее поведение.

| Поведение | Результат |
| -- | -- |
| Требуется `key` или `keyHash` | Возвращает `422` в режиме `hybrid` и `500` в режиме `file` с сообщением `data did not match any variant of untagged enum LocalAPIKey` |
| Запись сохраняет свой формат | Отправка `keyHash` в запись с `key` заменяет значение; исходный ключ больше не аутентифицирует |{{< version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
| `value.metadata.id` необходимо опустить | Возвращает `400` с сообщением `llm.apiKey resources must not include value.metadata.id`. Уберите поле из ответа списка перед обратной отправкой |{{< /version >}}{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
| Серверные метаданные сохраняются | Agentgateway сохраняет поля с префиксом `agentgateway.dev/` при их отсутствии. Изменение `agentgateway.dev/id` возвращает `400` с сообщением `llm.apiKey metadata field agentgateway.dev/id cannot be changed` |{{< /version >}}
| `metadata` заменяется, а не объединяется | Передавайте все нужные поля. Неуказанные поля удаляются |
| Неизвестный `id` | Возвращает `404`. Эта конечная точка только обновляет, но не создаёт |
| Успешное обновление | `revision` увеличивается, `createdAt` сохраняется{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}, `uid` сохраняется{{< /version >}} в режиме `hybrid` |

## Время распространения {#propagation-timing}

Agentgateway применяет запись асинхронно: изменение не обязательно видно в обработке трафика сразу после ответа API. На практике новый ключ принимается следующим запросом, а удалённый отклоняется следующим запросом. Запрос, уже выполняющийся при удалении ключа, может завершиться.

Клиент не должен зависеть от точного времени. Если скрипт создаёт ключ и сразу использует его, повторяйте запрос при `401` — статусе для нераспознанного ключа.
