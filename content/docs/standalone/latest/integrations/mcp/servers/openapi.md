---
title: OpenAPI
weight: 30
description: Предоставьте конечные точки OpenAPI как инструменты MCP в песочнице веб-интерфейса agentgateway
---

Предоставьте сервер {{< gloss "OpenAPI" >}}OpenAPI{{< /gloss >}} через agentgateway. После этого его конечные точки станут доступны как инструменты в песочнице веб-интерфейса agentgateway.

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. {{< reuse "agw-docs/snippets/prereq-uv.md" >}}
3. {{< reuse "agw-docs/snippets/prereq-docker.md" >}}
4. Для машин ARM64: [установите `maven`](https://maven.apache.org/install.html), чтобы собрать образ тестового сервера Petstore из исходного кода.

## Настройка сервера OpenAPI {#openapi-server}

Начните с настройки сервера OpenAPI. Вам нужна спецификация OpenAPI, например файл JSON или YAML, и работающий экземпляр сервера, предоставляющего API. В этих шагах используется [тестовый сервер Swagger Petstore](#petstore).

Обязательно задайте URL сервера в схеме OpenAPI. Если URL не указан, agentgateway использует `/` по умолчанию. При этом к путям схемы OpenAPI добавляется лишняя косая черта, что может нарушить запросы. Например, `/api/v1/` превращается в `//api/v1/`.

Чтобы избежать этого, явно задайте URL равным `/` в схеме OpenAPI, как в следующем примере.

```json
 "servers": [
    {
      "url": "/"
    }
  ]
```

### Тестовый сервер Petstore {#petstore}

Запустите [тестовый сервер Swagger Petstore](https://github.com/swagger-api/swagger-petstore) локально. Следующие шаги показывают получение, сборку и запуск сервера Petstore с помощью Docker и Maven. Вы также можете использовать собственный сервер OpenAPI, соответствующим образом изменив шаги.

{{< tabs >}}
{{% tab name="Машины AMD64" %}}

Вы можете получить и запустить тестовый сервер Petstore из Docker Hub.

1. Получите образ Docker сервера Petstore.

   ```sh
   docker pull swaggerapi/petstore3:unstable
   ```

2. Запустите сервер Petstore на порту 8080.

   ```sh
   docker run  --name swaggerapi-petstore3 -d -p 8080:8080 swaggerapi/petstore3:unstable
   ```

{{% /tab %}}
{{% tab name="ARM64 или другие машины" %}}

Соберите образ Docker из исходного кода. В примере образ собирается для машины ARM64.

1. Клонируйте [репозиторий Swagger Petstore](https://github.com/swagger-api/swagger-petstore).

   ```sh
   git clone https://github.com/swagger-api/swagger-petstore.git
   cd swagger-petstore
   ```

2. Соберите пакет проекта с помощью Maven.

   ```sh
   mvn package
   ```

3. Соберите образ Docker для своей платформы.

   ```sh
   docker buildx build --platform=linux/arm64 -t swaggerapi/petstore3:arm64 .
   ```

4. Запустите сервер Petstore на порту 8080.

   ```sh
   docker run -d -p 8080:8080 swaggerapi/petstore3:arm64
   ```

{{% /tab %}}
{{< /tabs >}}

## Настройка agentgateway {#agentgateway}

Из каталога, в котором вы планируете запускать agentgateway, загрузите и изучите схему OpenAPI сервера Petstore.

```sh
curl http://localhost:8080/api/v3/openapi.json > openapi.json
```

Затем подключите agentgateway к серверу Petstore. Можно использовать веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. В каталоге с файлом `openapi.json` создайте конфигурацию с пустым разделом `mcp` и запустите agentgateway. Сервер OpenAPI вы добавите в веб-интерфейсе.
   ```sh
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   mcp:
     port: 3000
     targets: []
   EOF
   agentgateway -f config.yaml
   ```
2. Откройте [http://localhost:15000/ui/mcp/servers](http://localhost:15000/ui/mcp/servers) (**MCP** > **Servers**) и нажмите **Add server**.
3. Введите `openapi` в **Server name** и выберите транспорт **OpenAPI**.
4. Замените **URL** на `localhost:8080` — адрес сервера Petstore.
5. В **Schema source** выберите **File**. Затем введите `openapi.json` в **Schema**. Относительный путь разрешается от каталога, в котором запущен agentgateway.

   {{< reuse-image src="img/ui-mcp-servers-add-openapi-file.png" srcDark="img/ui-mcp-servers-add-openapi-file-dark.png" alt="Панель Add MCP server для цели openapi с транспортом OpenAPI, URL localhost:8080 и файлом схемы openapi.json" >}}

6. Нажмите **Save server**.

Веб-интерфейс записывает ту же цель `openapi`, что и вкладка **Файл конфигурации**. Вкладка **Файл конфигурации** также добавляет политику CORS для песочницы веб-интерфейса. В веб-интерфейсе вы добавите эту политику с помощью **Apply CORS** при проверке настройки в следующем разделе.

Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Создайте файл конфигурации agentgateway, предоставляющий API Petstore в виде инструментов MCP.

   ```sh
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   mcp:
     port: 3000
     policies:
       cors:
         allowOrigins:
           - "*"
         allowHeaders:
           - "*"
     targets:
     - name: openapi
       openapi:
         schema:
           file: openapi.json
         host: localhost:8080
   EOF
   ```

   * **Слушатель**: HTTP-слушатель настроен и доступен на порту 3000.
   * **Бэкенд**: Бэкенд MCP настраивает сервер OpenAPI на основе тестового приложения Petstore.
   * **Схема OpenAPI**: Цель `openapi` задаёт источник схемы. Схему можно предоставить как путь к локальному файлу, встроенную строку или удалённый URL. В этом примере используется загруженный локальный файл `openapi.json`. Относительный путь разрешается от каталога, в котором запущен agentgateway.
   * **Политика CORS**: Позволяет песочнице веб-интерфейса agentgateway позднее вызывать сервер MCP.

2. Запустите agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```
{{% /tab %}}
{{< /tabs >}}

## Проверка доступа к API Petstore {#verify-access-to-the-petstore-apis}

1. Откройте [веб-интерфейс agentgateway](http://localhost:15000/ui/) для просмотра конфигурации слушателя и бэкенда.

2. В меню навигации в разделе **MCP** нажмите **Tool Playground**.

3. Если появится баннер с предложением разрешить доступ из браузера, нажмите **Apply CORS**. Это добавит источник веб-интерфейса в политику CORS MCP, чтобы песочница могла открыть сессию; конфигурация перезагрузится автоматически.

4. Нажмите **Initialize**. Веб-интерфейс agentgateway откроет сессию MCP и выведет операции Petstore из спецификации OpenAPI как инструменты.

5. Убедитесь, что панель **Result** показывает обнаруженные инструменты, например `getPetById`, `findPetsByStatus` и `addPet`. Agentgateway генерирует один инструмент для каждой операции спецификации, называя его по `operationId` операции.

   {{< reuse-image-light src="img/agentgateway-ui-tools-openapi.png" >}}
   {{< reuse-image-dark srcDark="img/agentgateway-ui-tools-openapi-dark.png" >}}

6. Проверьте доступ к API Petstore.
   1. В списке **Tool** выберите инструмент `getInventory`, который возвращает количество животных в магазине по статусам и не принимает параметров.
   2. Нажмите **Call tool**.
   3. Убедитесь, что панель **Result** возвращает `HTTP 200` и количества животных в **Tool output**.

      {{< reuse-image-light src="img/agentgateway-ui-tools-openapi-success.png" >}}
      {{< reuse-image-dark srcDark="img/agentgateway-ui-tools-openapi-success-dark.png" >}}


## Имена инструментов {#tool-names}

Agentgateway генерирует один инструмент MCP для каждой операции спецификации OpenAPI. Имя каждого инструмента берётся из поля `operationId` операции. Например, операция с `operationId: addPet` становится инструментом MCP `addPet`. Убедитесь, что каждая операция спецификации задаёт уникальный `operationId`, чтобы имена инструментов были предсказуемыми и не конфликтовали.

Agentgateway формирует инструменты при загрузке или перечитывании конфигурации. Если операцию нельзя преобразовать в инструмент, загрузка конфигурации завершается ошибкой. Например, у операции отсутствует `operationId` или задан параметр cookie, который agentgateway не поддерживает. Параметры cookie, заданные для всего пути, игнорируются. В сообщении указывается цель OpenAPI, например `openapi MCP target '<target-name>': information required: operation_id is required for /pets`.

## Содержимое ответа инструмента {#tool-response-content}

Agentgateway преобразует ответы OpenAPI в результаты или ошибки инструментов MCP в зависимости от статуса HTTP. Заголовок `Content-Type` и тело определяют содержимое результата.

| Ответ вышестоящего сервера | Результат инструмента MCP |
| ----------------- | --------------- |
| Объект JSON или JSON `null` | Структурированное содержимое в `structuredContent`. Список `content` также содержит блок `text` с сериализованным JSON. |
| Другое значение JSON, например массив или строка | Структурированное содержимое, оборачивающее значение в поле `data`, например `{"data":["cat","dog"]}`. |
| Текст, не являющийся корректным JSON | Блок `text` с телом. |
| Двоичное тело с типом `image/*` | Блок `image` с телом в кодировке base64 и медиатипом ответа, например `image/png`. |
| Двоичное тело с типом `audio/*` | Блок `audio` с телом в кодировке base64 и медиатипом ответа, например `audio/wav`. |
| Любое другое двоичное тело | Блок `resource` с телом в кодировке base64 в `blob`, медиатипом ответа и URI `tool://<tool name>`. |
| Пустое тело | Результат с пустым списком `content`. |

Для двоичных ответов без заголовка `Content-Type` используется `application/octet-stream`.

Agentgateway считает тело текстовым, если выполняется хотя бы одно из условий:

* `Content-Type` равен `text/*`, имеет подтип или суффикс `json`, `xml` или `yaml` либо равен `application/javascript`, `application/x-www-form-urlencoded` или `application/x-ndjson`.
* Тело является корректным UTF-8 и не содержит байтов NUL, независимо от `Content-Type`.

Например, `image/svg+xml` считается текстом из-за суффикса `xml`. Agentgateway сначала пытается разобрать все текстовые тела как JSON, включая помеченные `text/plain`.

### Ответы с ошибками {#tool-response-errors}

Код состояния меняет результат следующим образом:

* **Ответы `5xx`**: Клиент получает HTTP `500` с кодом ошибки JSON-RPC `-32603` (внутренняя ошибка) и сообщением `failed to send message`. Agentgateway записывает статус и тело вышестоящего ответа в журнал.
* **Все остальные ответы, включая `4xx`**: Клиент получает результат инструмента с типами содержимого, описанными выше. В результате `isError` задаётся равным `false`, а код состояния HTTP не включается.

Чтобы модель могла распознать неуспешный вызов, возвращайте тело ошибки, описывающее причину сбоя.

### Примеры результатов инструментов {#tool-response-examples}

Эти примеры показывают преобразование ответов вышестоящего сервера в результаты инструментов MCP.

* Ответ `200` с `Content-Type: application/json` и объектом JSON в теле:

  ```json
  {"jsonrpc":"2.0","id":2,"result":{"content":[{"type":"text","text":"{\"available\":7,\"pending\":2,\"sold\":1}"}],"structuredContent":{"available":7,"pending":2,"sold":1},"isError":false}}
  ```

* Ответ `200` с `Content-Type: application/json` и массивом JSON в теле:

  ```json
  {"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"{\"data\":[\"cat\",\"dog\"]}"}],"structuredContent":{"data":["cat","dog"]},"isError":false}}
  ```

* Ответ `200` с `Content-Type: text/plain` и телом `OK`:

  ```json
  {"jsonrpc":"2.0","id":4,"result":{"content":[{"type":"text","text":"OK"}],"isError":false}}
  ```

* Ответ `200` с `Content-Type: image/png`:

  ```json
  {"jsonrpc":"2.0","id":5,"result":{"content":[{"type":"image","data":"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAA=","mimeType":"image/png"}],"isError":false}}
  ```

* Ответ `200` с `Content-Type: audio/wav`:

  ```json
  {"jsonrpc":"2.0","id":6,"result":{"content":[{"type":"audio","data":"UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=","mimeType":"audio/wav"}],"isError":false}}
  ```

* Ответ `200` с `Content-Type: application/pdf` от инструмента `getReport`:

  ```json
  {"jsonrpc":"2.0","id":7,"result":{"content":[{"type":"resource","resource":{"uri":"tool://getReport","mimeType":"application/pdf","blob":"JVBERi0xLjQKJeLjz9MK"}}],"isError":false}}
  ```

* Ответ `204` с пустым телом:

  ```json
  {"jsonrpc":"2.0","id":8,"result":{"content":[],"isError":false}}
  ```

* Ответ `404` с `Content-Type: text/plain` и телом `Pet not found`:

  ```json
  {"jsonrpc":"2.0","id":9,"result":{"content":[{"type":"text","text":"Pet not found"}],"isError":false}}
  ```

* Ответ `500`:

  ```json
  {"jsonrpc":"2.0","id":10,"error":{"code":-32603,"message":"failed to send message"}}
  ```

## Параметры пути {#path-parameters}

Параметры пути OpenAPI всегда обязательны. В схеме инструмента MCP каждый параметр пути OpenAPI обязателен, даже если документ OpenAPI не указывает `required` или задаёт ему `false`.

Когда вызов инструмента заполняет параметр пути, значение должно быть строкой или числом. Строковые значения кодируются процентным кодированием перед пересылкой запроса вышестоящему серверу OpenAPI.

Agentgateway отклоняет вызов инструмента до отправки любого запроса вышестоящему серверу в следующих случаях:

- Отсутствует значение обязательного параметра пути.
- Значение параметра пути пустое.
- Значение параметра пути не является ни строкой, ни числом.
- Строковое значение при разделении по `/` или `\` содержит пустой сегмент пути либо сегмент `.` или `..`.

Клиент получает HTTP `500` с кодом ошибки JSON-RPC `-32603` (внутренняя ошибка) и сообщением `failed to send message`:

```json
{"jsonrpc":"2.0","id":2,"error":{"code":-32603,"message":"failed to send message"}}
```

В журнале agentgateway указываются параметр и причина. Например:

```console
error="mcp: failed to send message: invalid request: path parameter 'petId' is missing"
```

## Другие конфигурации {#other-configurations}

### URL схемы {#schema-url}

Получайте схему OpenAPI по удалённому URL. Agentgateway загружает схему при запуске.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте [http://localhost:15000/ui/mcp/servers](http://localhost:15000/ui/mcp/servers) (**MCP** > **Servers**). Для сервера `openapi`, добавленного в разделе [Настройка agentgateway](#agentgateway), нажмите значок **Edit server**.
2. В **Schema source** выберите **URL**.
3. Замените значение **Schema** URL схемы, например `http://localhost:8080/api/v3/openapi.json`.

   {{< reuse-image src="img/ui-mcp-servers-edit-openapi-url.png" srcDark="img/ui-mcp-servers-edit-openapi-url-dark.png" alt="Панель Edit MCP server для цели openapi с URL схемы http://localhost:8080/api/v3/openapi.json" >}}

4. Нажмите **Save server**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    cors:
      allowOrigins:
        - "*"
      allowHeaders:
        - "*"
  targets:
  - name: openapi
    openapi:
      schema:
        url: http://localhost:8080/api/v3/openapi.json
      host: localhost:8080
```
{{% /tab %}}
{{< /tabs >}}

### Встроенная схема {#inline-schema}

Встройте схему OpenAPI непосредственно как строку.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте [http://localhost:15000/ui/mcp/servers](http://localhost:15000/ui/mcp/servers) (**MCP** > **Servers**). Для сервера `openapi`, добавленного в разделе [Настройка agentgateway](#agentgateway), нажмите значок **Edit server**.
2. В **Schema source** выберите **Inline**.
3. В редакторе **Schema** замените текущее значение документом OpenAPI, например JSON из вкладки **Файл конфигурации**. Редактор сохраняет предыдущий путь или URL схемы, пока вы его не замените.

   {{< reuse-image src="img/ui-mcp-servers-edit-openapi-inline.png" srcDark="img/ui-mcp-servers-edit-openapi-inline-dark.png" alt="Панель Edit MCP server для цели openapi со встроенной схемой OpenAPI Petstore" >}}

4. Нажмите **Save server**.

Веб-интерфейс сохраняет документ как многострочную строку в поле `schema`, как на вкладке **Файл конфигурации**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  policies:
    cors:
      allowOrigins:
        - "*"
      allowHeaders:
        - "*"
  targets:
  - name: openapi
    openapi:
      schema: |
        {
          "openapi": "3.0.0",
          "info": { "title": "Petstore", "version": "1.0.0" },
          "servers": [{ "url": "/" }],
          "paths": {
            "/pet/{petId}": {
              "get": {
                "operationId": "getPetById",
                "summary": "Find pet by ID",
                "parameters": [
                  {
                    "name": "petId",
                    "in": "path",
                    "required": true,
                    "schema": { "type": "integer", "format": "int64" }
                  }
                ],
                "responses": { "200": { "description": "successful operation" } }
              }
            }
          }
        }
      host: localhost:8080
```
{{% /tab %}}
{{< /tabs >}}

### Переопределение пути сервера из схемы {#override-schema-server-path}

По умолчанию пути операций используют путь из URL сервера в схеме OpenAPI. Чтобы заменить этот префикс без редактирования схемы, задайте некорневой путь в URI `host` цели. Если цель использует `host`/`port`/`path` или `backend`, вместо этого задайте `path`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
mcp:
  port: 3000
  targets:
  - name: openapi
    openapi:
      host: https://example.com/api
      schema:
        url: https://example.com/openapi.json
```

С этой конфигурацией операция `/users` пересылается на `https://example.com/api/users`. Проверка конфигурации отклоняет пути, которые не начинаются с одиночной `/`. Также отклоняются пути со строкой запроса, фрагментом или обратной косой чертой.

Если путь не указан, пустой или равен `/`, цель продолжает использовать путь сервера из схемы. Чтобы направлять запросы в корень, когда схема задаёт путь сервера, измените URL сервера в схеме на `/`.

### Сессии без сохранения состояния {#stateless-sessions}

Бэкенды OpenAPI по своей природе не сохраняют состояние, поскольку преобразуют стандартные конечные точки REST в инструменты MCP. Можно задать `statefulMode: stateless` на бэкенде MCP, чтобы пропустить отслеживание сессий. В режиме без сохранения состояния шлюз автоматически оборачивает каждый запрос последовательностью инициализации, чтобы вышестоящий сервер обрабатывал каждый запрос независимо.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Откройте [http://localhost:15000/ui/mcp/servers](http://localhost:15000/ui/mcp/servers) (**MCP** > **Servers**) и нажмите **Settings**. Разверните **MCP behavior**.
2. В **State mode** выберите **Stateless**.

   {{< reuse-image src="img/ui-mcp-settings-stateless.png" srcDark="img/ui-mcp-settings-stateless-dark.png" alt="Панель настроек серверов MCP с режимом состояния Stateless" >}}

3. Нажмите **Save settings**.

Веб-интерфейс задаёт `statefulMode` равным `stateless`, как на вкладке **Файл конфигурации**. Он также задаёт `failureMode` равным `failClosed` и записывает пустой список `gateways`.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
mcp:
  port: 3000
  statefulMode: stateless
  targets:
  - name: openapi
    openapi:
      schema:
        url: http://localhost:8080/api/v3/openapi.json
      host: localhost:8080
```
{{% /tab %}}
{{< /tabs >}}
