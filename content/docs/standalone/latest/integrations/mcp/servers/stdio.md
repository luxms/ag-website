---
title: Stdio
weight: 10
description: Запустите локальный сервер MCP как подпроцесс и предоставьте доступ к нему через agentgateway по stdio.
---

Бэкенд MCP позволяет предоставлять доступ к серверам MCP через agentgateway с помощью {{< gloss "STDIO (Standard Input/Output)" >}}STDIO{{< /gloss >}}.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Настройка agentgateway {#configure-the-agentgateway}

Добавьте сервер MCP через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
1. Создайте конфигурацию с пустым разделом `mcp` и запустите agentgateway. Сервер MCP вы добавите через веб-интерфейс.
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
3. Введите `everything` в поле **Server name** и выберите транспорт **Command Line**.
4. Введите `npx` в поле **Command** и `@modelcontextprotocol/server-everything` в поле **Arguments**.

   {{< reuse-image src="img/ui-mcp-servers-add-stdio.png" srcDark="img/ui-mcp-servers-add-stdio-dark.png" alt="Панель добавления сервера MCP для назначения everything с командой npx и аргументом @modelcontextprotocol/server-everything" >}}

5. Нажмите **Save server**.

Веб-интерфейс записывает то же назначение `everything`, что и пример конфигурации, а также пустое отображение `env` и `clear_env: false`. Поле **Arguments** разделяется по пробелам. Для аргумента с пробелом используйте значок **Raw** (`<>`) в заголовке панели.

Пример конфигурации также задаёт политику CORS для площадки тестирования. При настройке через веб-интерфейс добавьте эту политику кнопкой **Apply CORS** во время проверки в следующем разделе.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Загрузите конфигурацию MCP для agentgateway.

   ```yaml
   curl -L https://raw.githubusercontent.com/agentgateway/agentgateway/v1.8.0/examples/mcp-basic/config.yaml -o config.yaml
   ```

2. Изучите файл конфигурации.

   ```
   cat config.yaml
   ```

   {{% github-yaml  url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.8.0/examples/mcp-basic/config.yaml" %}}

   {{< reuse "agw-docs/snippets/review-table.md" >}}

   {{< reuse "agw-docs/snippets/example-basic-mcp.md" >}}

3. Запустите agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```
{{% /tab %}}
{{< /tabs >}}

## Проверка доступа к инструментам {#verify-access-to-tools}

1. Откройте [веб-интерфейс agentgateway](http://localhost:15000/ui/), чтобы просмотреть настройки слушателя и бэкенда.

2. Подключитесь к тестовому серверу MCP через площадку тестирования веб-интерфейса agentgateway.

   1. В меню навигации в разделе **MCP** нажмите **Tool Playground**.
   2. Если появится уведомление **Browser access is not allowed**, нажмите **Apply CORS**, чтобы площадка тестирования могла обращаться к слушателю MCP из веб-интерфейса.
   3. Нажмите **Initialize**, чтобы открыть сеанс MCP. Веб-интерфейс agentgateway подключится к настроенному назначению и покажет доступные инструменты.

      {{< reuse-image-light src="img/ui-playground-tools.png" >}}
      {{< reuse-image-dark srcDark="img/ui-playground-tools-dark.png" >}}

3. Проверьте доступ к инструменту.
   1. В списке **Tool** выберите инструмент `echo`.
   2. В поле **Message** введите любую строку, например `This is my first agentgateway setup.`, и нажмите **Call tool**.
   3. Убедитесь, что карточка **Result** показывает ответ `HTTP 200` с повтором вашего сообщения.

      {{< reuse-image-light src="img/ui-playground-tool-echo.png" >}}
      {{< reuse-image-dark srcDark="img/ui-playground-tool-echo-dark.png" >}}

## Тайм-аут запроса {#request-timeout}

По умолчанию agentgateway ждёт до 10 секунд ответа цели `stdio` на каждый запрос. Если дочерний процесс не отвечает вовремя, клиент получает ответ `504`. Чтобы изменить предел, задайте `mcp.policies.timeout.backendRequestTimeout`. В конфигурации на основе маршрутов задайте `routes[].policies.timeout.backendRequestTimeout`.

```yaml
mcp:
  port: 3000
  policies:
    timeout:
      backendRequestTimeout: 30s
```

Настройка маршрута `requestTimeout` может сократить предел, но не увеличить его сверх `backendRequestTimeout`. Настройка бэкенда `policies.http.requestTimeout` не применяется к целям `stdio`. См. [«Тайм-ауты маршрута»]({{< link-hextra path="/documentation/configuration/resiliency/timeouts#route-timeouts" >}}).
