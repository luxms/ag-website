Направляйте HTTP-трафик простому локальному бэкенду (httpbin) с помощью исполняемого файла agentgateway.

```mermaid
flowchart LR
    A[client] -->|localhost:3000| B[agentgateway]
    B --> C[httpbin]
```

1. Клиент отправляет запросы в agentgateway на порт 3000.
2. Agentgateway перенаправляет запросы бэкенду httpbin согласно настройкам маршрута и бэкенда.
3. Httpbin формирует ответ, а agentgateway возвращает его клиенту.

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/quickstart/install-prereq.md" >}}

2. Установите [Docker](https://docs.docker.com/get-started/get-docker/) для запуска httpbin.

## Порядок действий {#steps}

{{% steps %}}

### Шаг 1: Запустите httpbin в Docker {#step-1-start-httpbin-in-docker}

Запустите образ httpbin с прослушиванием порта 80 внутри контейнера. Сопоставьте его с портом хоста, например 8000, чтобы agentgateway мог обращаться к нему.

{{< tabs >}}
{{% tab name="Linux" %}}

```sh
docker run --rm -d -p 8000:80 --name httpbin kennethreitz/httpbin
```
{{% /tab %}}
{{% tab name="macOS (Apple Silicon)" %}}

```sh
docker run --rm -d --platform linux/amd64 -p 8000:80 --name httpbin kennethreitz/httpbin
```
{{% /tab %}}
{{< /tabs >}}

Убедитесь, что httpbin отвечает.

```sh
curl -s http://localhost:8000/headers | head -20 || true
```

Пример вывода:

```json
{
  "headers": {
    "Accept": "*/*",
    "Host": "localhost:8000",
    "User-Agent": "curl/8.7.1"
  }
}
```

### Шаг 2: Настройте маршрутизацию в agentgateway к httpbin {#step-2-configure-agentgateway-to-route-to-httpbin}

Добавьте шлюз и маршрут через веб-интерфейс или укажите их в файле конфигурации.

{{< tabs >}}
{{% tab name="Интерфейс" %}}
Поскольку вы добавите шлюз и маршрут через веб-интерфейс, запустите agentgateway без файла конфигурации. При запуске без указания конфигурации `agentgateway` создаёт базовый файл `~/.config/agentgateway/config.yaml` и автоматически использует его.

1. В отдельном терминале запустите agentgateway.

   ```sh
   agentgateway
   ```

2. Откройте [веб-интерфейс agentgateway](http://localhost:4000/ui/).

   * При первом запуске веб-интерфейса мастер приветствия уже включает строку **API**, поскольку базовая конфигурация содержит шлюз. Нажмите **Continue**.
   * Если вы уже открывали веб-интерфейс, на главной странице **Gateway Overview** строка **Traffic** уже включена.

3. Добавьте шлюз.
   1. В разделе **Traffic** меню навигации нажмите **Gateways**.
   2. Нажмите **Add gateway**, укажите `httpbin` в поле **Name** и `3000` в поле **Port**, затем нажмите **Save gateway**.

      Базовая конфигурация уже создала шлюз `default` на порту 4000. Имя `default` зарезервировано за ним, поэтому выберите другое имя для нового шлюза.

4. Добавьте маршрут к httpbin.
   1. Нажмите **Routes**, затем **Add route**.
   2. В поле **Gateway** выберите созданный шлюз `httpbin`.
   3. В поле **Name** введите `httpbin`. Кнопка **Save route** недоступна, пока у маршрута нет имени.
   4. В разделе **Backends** нажмите **Add backend**, оставьте тип назначения **Host** и укажите адрес `127.0.0.1:8000`.
   5. Нажмите **Save route**.

   {{< reuse-image-light src="img/ui-traffic-add-route.png" >}}
   {{< reuse-image-dark srcDark="img/ui-traffic-add-route-dark.png" >}}
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
1. Создайте файл конфигурации со шлюзом на порту 3000 и маршрутом к httpbin.

   ```yaml
   cat > config.yaml << 'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     httpbin:
       port: 3000
       protocol: HTTP
   routes:
   - name: httpbin
     gateways: [httpbin]
     backends:
     - host: 127.0.0.1:8000
   EOF
   ```

2. В отдельном терминале запустите agentgateway с файлом конфигурации.

   ```sh
   agentgateway -f config.yaml
   ```
{{% /tab %}}
{{< /tabs >}}

### Шаг 3: Отправьте запрос через agentgateway {#step-3-send-a-request-through-agentgateway}

Отправьте запрос в agentgateway на порт 3000. Agentgateway перенаправит его в httpbin и вернёт вам ответ.

```sh
curl -i http://localhost:3000/headers
```

Пример ответа (статус и заголовки):

```txt
HTTP/1.1 200 OK
content-type: application/json
...
```

Пример тела JSON:

```json
{
  "headers": {
    "Accept": "*/*",
    "Host": "localhost:3000",
    "User-Agent": "curl/8.7.1"
  }
}
```

Попробуйте обратиться через agentgateway к другим конечным точкам httpbin, например следующим.

```sh
curl -s http://localhost:3000/get
curl -s http://localhost:3000/post -X POST -H "Content-Type: application/json" -d '{"key":"value"}'
```

### Шаг 4 (необязательно): остановите httpbin {#step-4-optional-stop-httpbin}

После завершения работы остановите и удалите контейнер httpbin.

```sh
docker stop httpbin
```

{{% /steps %}}

## Дальнейшие действия {#next-steps}

Изучите другие руководства по управлению API с помощью agentgateway.

{{< cards >}}
  {{< card path="/documentation/configuration/traffic-management/" title="Управление трафиком" subtitle="Управляйте трафиком с помощью условий соответствия, перенаправлений, буферизации тела, перезаписи и преобразований." >}}
  {{< card path="/documentation/configuration/resiliency/" title="Отказоустойчивость" subtitle="Настройте повторные попытки, тайм-ауты, ограничения частоты запросов и зеркалирование для повышения отказоустойчивости." >}}
  {{< card path="/documentation/configuration/security/" title="Безопасность" subtitle="Защитите бэкенды и маршруты с помощью политик безопасности, аутентификации, авторизации и ограничения частоты запросов." >}}
{{< /cards >}}
