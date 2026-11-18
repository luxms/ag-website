---
title: Виртуальный MCP
weight: 20
description: Объедините несколько серверов MCP в единый виртуальный бэкенд MCP
---

Объедините инструменты нескольких серверов MCP на agentgateway с помощью {{< gloss "Multiplex" >}}мультиплексирования{{< /gloss >}} MCP.

## О мультиплексировании {#about}

Мультиплексирование объединяет несколько серверов MCP (целей) внутри одного бэкенда в единый сервер MCP. Все цели предоставляются вместе, поэтому клиенты могут одновременно обращаться к инструментам всех целей. По умолчанию, если у бэкенда несколько целей, к именам инструментов добавляется префикс имени цели (например, `time_get_current_time`, `everything_echo`), чтобы избежать конфликтов. Это поведение можно изменить полем `prefixMode`, описанным в разделе [Префиксы имён инструментов](#tool-name-prefixing).

Мультиплексирование возникает при размещении нескольких целей в одном бэкенде и не является свойством раздела верхнего уровня `mcp`. Тот же результат получается с `routes[].backends[].mcp`. Чтобы предоставить каждый сервер MCP по собственному пути, создайте для каждого отдельный бэкенд. О выборе варианта и его влиянии на аутентификацию см. [Режимы конфигурации MCP]({{< link-hextra path="/documentation/mcp/configuration-modes" >}}).

{{% details title="Пример конфигурации мультиплексирования" closed="false" %}}

```yaml
mcp:
  port: 3000
  # Multiple targets for multiplexing
  targets:
  - name: time
    stdio:
      cmd: uvx
      args: ["--with", "mcp<2", "mcp-server-time"]
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{% /details %}}
**Мультиплексирование и балансировка нагрузки**
Хотя настраиваются они похоже, мультиплексирование отличается от балансировки нагрузки. Балансировка распределяет запросы между несколькими бэкендами. Каждый запрос направляется в один бэкенд, выбранный по весу. Балансировка настраивается несколькими бэкендами маршрута, а не несколькими целями. Подробнее см. [Маршрутизация к бэкендам]({{< link-hextra path="/documentation/configuration/traffic-management/matching/#backend-routing" >}}).
{{% details title="Пример конфигурации балансировки нагрузки" closed="true" %}}
```yaml
routes:
  - backends:           # Multiple backends = load balancing
      - mcp:
          targets:
            - name: everything
              stdio:
                cmd: npx
                args: ["@modelcontextprotocol/server-everything"]
        weight: 1
      - mcp:
          targets:
            - name: everything
              stdio:
                cmd: npx
                args: ["@modelcontextprotocol/server-everything"]
        weight: 1
```
{{% /details %}}

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. {{< reuse "agw-docs/snippets/prereq-uv.md" >}}

## Настройка agentgateway {#configure-the-agentgateway}

Серверы MCP можно добавить в веб-интерфейсе или файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Веб-интерфейс добавляет обе цели в раздел верхнего уровня `mcp`, как в [примере конфигурации мультиплексирования](#about). Загружаемая конфигурация на вкладке **Файл конфигурации** вместо этого помещает те же цели в бэкенд маршрута. Оба варианта мультиплексируют цели одинаково.

1. Создайте конфигурацию с пустым разделом `mcp` и запустите agentgateway. Серверы MCP вы добавите в веб-интерфейсе.
   ```sh
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   mcp:
     port: 3000
     targets: []
   EOF
   agentgateway -f config.yaml
   ```
2. Откройте [http://localhost:15000/ui/mcp/servers](http://localhost:15000/ui/mcp/servers) (**MCP** > **Servers**) и добавьте сервер `time`.
   1. Нажмите **Add server**.
   2. Введите `time` в **Server name** и выберите транспорт **Command Line**. Имена целей не могут содержать символы подчёркивания (`_`).
   3. Введите `uvx` в **Command** и `--with mcp<2 mcp-server-time` в **Arguments**.

      {{< reuse-image src="img/ui-mcp-servers-add-time.png" srcDark="img/ui-mcp-servers-add-time-dark.png" alt="Панель Add MCP server для цели time с командой uvx и аргументами mcp-server-time" >}}

   4. Нажмите **Save server**.
3. Добавьте сервер `everything`.
   1. Нажмите **Add server**.
   2. Введите `everything` в **Server name** и выберите транспорт **Command Line**.
   3. Введите `npx` в **Command** и `@modelcontextprotocol/server-everything` в **Arguments**.
   4. Нажмите **Save server**.

Страница **MCP Servers** показывает оба сервера. Веб-интерфейс записывает каждую цель с пустой картой `env` и `clear_env: false`.

Для использования песочницы веб-интерфейса также нужна политика CORS. В веб-интерфейсе вы добавите её с помощью **Apply CORS** при проверке настройки в следующем разделе.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Загрузите конфигурацию мультиплексирования для agentgateway.

   ```yaml
   curl -L https://raw.githubusercontent.com/agentgateway/agentgateway/v1.7.0/examples/mcp-multiplex/config.yaml -o config.yaml
   ```

2. Изучите файл конфигурации.

   ```sh
   cat config.yaml
   ```

   {{% github-yaml url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.7.0/examples/mcp-multiplex/config.yaml" %}}

   * **Слушатель**: HTTP-слушатель настроен и привязан к порту 3000. Он включает базовый маршрут, направляющий весь трафик в бэкенд MCP.
   * **Бэкенд**: Бэкенд MCP определяет две **цели**: `time` и `everything`. Учтите, что имена целей не могут содержать символы подчёркивания (`_`). Эти цели мультиплексируются и предоставляются клиентам как единый сервер MCP. Доступны все инструменты обеих целей с префиксом имени цели.

3. Необязательно: чтобы позднее использовать песочницу веб-интерфейса agentgateway, добавьте к маршруту политику `cors`. Замените содержимое `config.yaml` следующим полным примером, сохраняющим обе цели и добавляющим политику. Конфигурация автоматически перезагружается при сохранении файла.

      ```yaml
      # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
      gateways:
        default:
          port: 3000
      routes:
      - policies:
          cors:
            allowOrigins: ["*"]
            allowHeaders: ["*"]
            exposeHeaders: ["Mcp-Session-Id"]
        backends:
        - mcp:
            targets:
            - name: time
              stdio:
                cmd: uvx
                # Constrain the MCP SDK until mcp-server-time supports mcp 2.x.
                args: ["--with", "mcp<2", "mcp-server-time"]
            - name: everything
              stdio:
                cmd: npx
                args: ["@modelcontextprotocol/server-everything"]
      ```

4. Запустите agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```
{{% /tab %}}
{{< /tabs >}}

## Проверка доступа к инструментам {#verify-access-to-tools}

1. Откройте [веб-интерфейс agentgateway](http://localhost:15000/ui/) для просмотра конфигурации слушателя и целей.

2. В меню навигации в разделе **MCP** нажмите **Tool Playground**.

3. Если появится баннер с предложением разрешить доступ из браузера, нажмите **Apply CORS**. Это добавит источник веб-интерфейса в политику CORS MCP, чтобы песочница могла открыть сессию; конфигурация перезагрузится автоматически.

4. Нажмите **Initialize**. Веб-интерфейс agentgateway откроет сессию MCP и выведет инструменты, предоставляемые всеми целями бэкенда.

5. Убедитесь, что панель **Result** показывает обнаруженные инструменты и каждое имя имеет префикс цели, например `everything_echo` и `time_get_current_time`. Теперь вы видите объединённый набор инструментов всех целей бэкенда.

   {{< reuse-image-light src="img/ui-playground-multi-tools.png" >}}
   {{< reuse-image-dark srcDark="img/ui-playground-multi-tools-dark.png" >}}

6. Проверьте доступ к инструменту цели `everything`.
   1. В списке **Tool** выберите инструмент `everything_echo`.
   2. В поле **Message** введите любую строку, например `hello world`, и нажмите **Call tool**.
   3. Убедитесь, что панель **Result** возвращает `HTTP 200`, а **Tool output** повторяет ваше сообщение.

      {{< reuse-image-light src="img/agentgateway-ui-tool-echo-hello.png" >}}
      {{< reuse-image-dark srcDark="img/agentgateway-ui-tool-echo-hello-dark.png" >}}

7. Проверьте доступ к инструменту цели `time`.
   1. В списке **Tool** выберите инструмент `time_get_current_time`.
   2. В поле **timezone** введите часовой пояс, например `America/New_York`, и нажмите **Call tool**.
   3. Убедитесь, что панель **Result** возвращает `HTTP 200` с текущим временем в **Tool output**.

      {{< reuse-image-light src="img/ui-tool-time-current.png" >}}
      {{< reuse-image-dark srcDark="img/ui-tool-time-current-dark.png" >}}

## Префиксы имён инструментов {#tool-name-prefixing}

При мультиплексировании нескольких целей agentgateway добавляет имя цели к именам инструментов и промптов, чтобы одинаковые имена разных серверов не конфликтовали. URI ресурсов сохраняют сведения о маршрутизации к цели и не затрагиваются. Управляйте этим поведением полем `prefixMode` конфигурации MCP.

| `prefixMode` | Поведение |
|--------------|----------|
| `conditional` (по умолчанию) | Добавлять префикс к именам инструментов и промптов только при наличии более одной цели у бэкенда. |
| `always` | Всегда добавлять префикс, даже если у бэкенда одна цель. |
| `never` | Никогда не добавлять префикс. Вызовы маршрутизируются поиском цели, обслуживающей имя, поэтому имена должны быть уникальны среди всех целей. |

Используйте `never`, когда клиентам нужно вызывать инструменты по исходным именам, например для [MCP Apps]({{< link-hextra path="/documentation/mcp/apps" >}}), вызывающих инструменты из отображённого веб-интерфейса. Поскольку имена без префиксов должны быть уникальны, agentgateway не запускается, если в этом режиме две цели предоставляют инструмент с одинаковым именем.

Режим префиксов можно задать в веб-интерфейсе или файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте [http://localhost:15000/ui/mcp/servers](http://localhost:15000/ui/mcp/servers) (**MCP** > **Servers**) и нажмите **Settings**. Разверните **MCP behavior**.
2. В **Prefix mode** выберите **Never**.
3. Проверьте **State mode**. Если `statefulMode` не задан в конфигурации, панель всё равно показывает **Stateless** и сохраняет его, поэтому выберите **Stateful**, чтобы сохранить стандартное поведение сессий.

   {{< reuse-image src="img/ui-mcp-settings-prefix-never.png" srcDark="img/ui-mcp-settings-prefix-never-dark.png" alt="Панель настроек серверов MCP с режимом префиксов Never и режимом состояния Stateful" >}}

4. Нажмите **Save settings**.

Веб-интерфейс задаёт `prefixMode` равным `never`, как на вкладке **Файл конфигурации**. Он также записывает выбранный режим состояния, задаёт `failureMode` равным `failClosed` и записывает пустой список `gateways`. Вариант **None** удаляет `prefixMode`, поэтому применяется стандартное поведение `conditional` и имена по-прежнему получают префикс, если у бэкенда несколько целей.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  prefixMode: never
  targets:
  - name: time
    stdio:
      cmd: uvx
      args: ["--with", "mcp<2", "mcp-server-time"]
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{% /tab %}}
{{< /tabs >}}

> [!NOTE]
> Цель `time` фиксирует MCP Python SDK с помощью `--with mcp<2`, поскольку `mcp-server-time` ещё не поддерживает версию 2.x SDK. Без этого ограничения цель не запускается. Удалите ограничение, когда `mcp-server-time` добавит поддержку.

## Условия целей {#target-conditions}

Задайте `condition` для цели MCP, чтобы включать её только тогда, когда выражение CEL возвращает `true`. Не задавайте `condition`, чтобы всегда включать цель. Для условия требуется не менее двух настроенных целей.

Выражение может читать атрибуты запроса, например заголовки, и `mcp.target.name` — проверяемую цель. При настроенной аутентификации оно также может читать удостоверение прошедшего аутентификацию субъекта.

Agentgateway вычисляет условия до обращения к целям. Политика `mcpAuthorization` фильтрует ответы со списками после обращения agentgateway к целям. Сравнение вариантов фильтрации см. в разделе [О защитных проверках MCP]({{< link-hextra path="/documentation/mcp/guardrails/about" >}}).

Если все условия возвращают `false`, клиенты видят пустой виртуальный сервер MCP.

Следующий пример всегда включает цель `everything`, а цель `time` — только если запрос содержит заголовок `x-include-time: true`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  targets:
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
  - name: time
    condition: '"x-include-time" in request.headers && request.headers["x-include-time"] == "true"'
    stdio:
      cmd: uvx
      args: ["--with", "mcp<2", "mcp-server-time"]
```

Настройте клиент MCP на отправку `x-include-time: true` в запросах, включая инициализацию, чтобы предоставить инструменты вроде `time_get_current_time` наряду с `everything_echo`. Без этого заголовка или при другом значении участвует только цель `everything`.

Условия выполняются при каждом запросе. Учитывайте следующее поведение:

* **Сессии с сохранением состояния (по умолчанию)**: Каждый запрос должен выбирать те же цели, что и при инициализации. Изменение, например удаление заголовка `x-include-time`, приводит к `404` с `session not found`.
* **Восстановление сессии**: После `404` сессии спецификация MCP требует от клиента начать новую сессию. Её запросы определяют новый набор целей.
* **Сессии без сохранения состояния**: В режиме без сохранения состояния каждый запрос использует цели, выбранные его условиями.
* **Стабильные имена**: Имена инструментов и промптов сохраняют префикс имени цели, даже если осталась только одна цель.
* **Исключённые цели**: Их инструменты отсутствуют в списках. Вызовы этих инструментов завершаются сбоем, поскольку цель не входит в сессию.
* **Ошибки вычисления**: Agentgateway исключает цель, если её условие не удаётся вычислить, например при чтении отсутствующего утверждения JWT.

| Поле | Описание |
| ----- | ----------- |
| `mcp.targets[].condition` | Необязательное выражение CEL, определяющее участие цели в виртуальном запросе MCP. Выражение должно возвращать логическое значение. |
| `mcp.target.name` | Имя цели MCP для текущей операции в области цели, включая вычисление условия. |

## Переопределение сведений о сервере {#server-information-overrides}

При мультиплексировании нескольких целей клиент получает значения `serverInfo` MCP шлюза и инструкции. Для настройки этих метаданных задайте блок `server` в конфигурации MCP. Переопределение применяется только к мультиплексируемым целям. Бэкенд с одной целью сохраняет обычные метаданные целевого сервера.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте [http://localhost:15000/ui/mcp/servers](http://localhost:15000/ui/mcp/servers) (**MCP** > **Servers**) и нажмите **Settings**. Разверните **Server info**.
2. В **Name** и **Version** введите `company-mcp-gateway` и `2026.09`. Задайте оба поля или оставьте оба пустыми.
3. В **Title** введите `Company MCP Gateway`.
4. В **Instructions** введите `Use this gateway to access approved internal MCP tools.`
5. Разверните **MCP behavior**. Проверьте **State mode**. Если `statefulMode` не задан в конфигурации, панель всё равно показывает **Stateless** и сохраняет его, поэтому выберите **Stateful**, чтобы сохранить стандартное поведение сессий.
6. Нажмите **Save settings**.

Веб-интерфейс задаёт блок `server`, как на вкладке **Файл конфигурации**. Он также записывает другие значения панели: выбранный режим состояния, `failureMode` (`failClosed`, если значение не задано) и пустой список `gateways` с портом, если шлюз не привязан. Чтобы удалить переопределения, очистите все четыре поля и сохраните.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  server:
    name: company-mcp-gateway
    version: "2026.09"
    title: Company MCP Gateway
    instructions: "Use this gateway to access approved internal MCP tools."
  targets:
  - name: time
    stdio:
      cmd: uvx
      args: ["--with", "mcp<2", "mcp-server-time"]
  - name: everything
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```
{{% /tab %}}
{{< /tabs >}}

| Поле | Описание |
| ----- | ----------- |
| `mcp.server` | Необязательные переопределения ответа MCP `serverInfo` и инструкций шлюза в ответах `initialize` и `server/discover`. Не задавайте этот блок, чтобы сохранить значения по умолчанию. |
| `mcp.server.name` | Значение, сообщаемое в `serverInfo.name`. Задавайте вместе с `mcp.server.version`. Если задано только одно из двух полей, конфигурация некорректна. |
| `mcp.server.version` | Значение, сообщаемое в `serverInfo.version`. Задавайте вместе с `mcp.server.name`. Если задано только одно из двух полей, конфигурация некорректна. |
| `mcp.server.title` | Необязательное значение, сообщаемое в `serverInfo.title`. Это поле можно задать без `mcp.server.name` или `mcp.server.version`. |
| `mcp.server.instructions` | Вступительные инструкции шлюза, передаваемые клиентам. Если вышестоящие цели тоже возвращают инструкции, объединённые инструкции целей начинаются с этого значения. |

## Возможности и уведомления об изменениях {#capabilities}

Для сессий с несколькими целями agentgateway объединяет их возможности в один результат `initialize`. Инструменты, промпты и ресурсы всегда включены.

Каждая из следующих возможностей сообщается только в том случае, если её предоставляет хотя бы одна цель сессии:

- `tools.listChanged`
- `prompts.listChanged`
- `resources.listChanged`
- `resources.subscribe`

При заданном `statefulMode: stateless` результат `initialize` не включает эти возможности даже для одной цели. У сессий без сохранения состояния нет потока уведомлений.

Клиенты, использующие `server/discover`, получают те же объединённые возможности независимо от `statefulMode`. Они получают уведомления через `subscriptions/listen`.

Agentgateway пропускает цели, не поддерживающие `subscriptions/listen`, не прерывая поток.

Если ни одна цель не предоставляет возможность, результат её не включает. Например, бэкенд, цели которого не предоставляют ни одной из этих возможностей, возвращает `"tools": {}`, `"prompts": {}` и `"resources": {}`.

В этом руководстве цель `everything` сообщает все эти возможности, а цель `time` — ни одной.

Запустите конфигурацию из раздела [Настройка agentgateway](#configure-the-agentgateway). Инициализируйте сессию и изучите возвращённые возможности.

```sh
curl -s http://localhost:3000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1.0.0"}}}' \
  | sed -n 's/^data: //p' | jq '.result.capabilities'
```

Возможности получены от цели `everything`.

Пример вывода:

```json
{
  "prompts": {
    "listChanged": true
  },
  "resources": {
    "subscribe": true,
    "listChanged": true
  },
  "tools": {
    "listChanged": true
  }
}
```


## Следующие шаги {#next-steps}

- Применяйте разные политики к разным целям MCP с помощью [политик целей MCP]({{< link-hextra path="/documentation/mcp/mcp-target-policies/" >}}).
