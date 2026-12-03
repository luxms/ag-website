---
title: Сжатие
weight: 18
description: Сжимайте ответы клиентам и распаковывайте закодированные тела запросов.
---

Применяется к: {{< badge content="Маршрут" path="/documentation/configuration/routes/" >}}

Используйте политику `policies.compression` для сжатия ответов и распаковки запросов. На одном маршруте можно настроить одну или обе операции.

## О сжатии {#about-compression}

{{< reuse "agw-docs/snippets/compression-about.md" >}}

## Настройки сжатия {#compression-settings}

Политика `compression` принимает блок `response`, `request` или оба блока.

Выберите `gzip`, `brotli`, `deflate` или `zstd`. Если `algorithms` не задано, используется `gzip`. Обозначение Brotli в HTTP — `br`.

В следующем примере ответы сжимаются алгоритмом `gzip` или `brotli`, а тела запросов распаковываются из `gzip`.

```yaml
policies:
  compression:
    response:
      compress:
        algorithms: [gzip, brotli]
    request:
      decompress: {}
```

| Поле | Описание | По умолчанию |
| -- | -- | -- |
| `policies.compression.response.compress.algorithms` | Алгоритмы сжатия ответа в порядке предпочтения. Если поле не задано, используется значение по умолчанию. Пустой список не проходит проверку. | `[gzip]` |
| `policies.compression.request.decompress.algorithms` | Алгоритмы распаковки тела запроса. Если поле не задано, используется значение по умолчанию. Пустой список не проходит проверку. | `[gzip]` |

Полный список полей приведён в [справочнике конфигурации]({{< link-hextra path="/reference/configuration/" >}}).

## Перед началом {#before-you-begin}

1. {{< reuse "agw-docs/snippets/compression-prereq-binary.md" >}}
2. {{< reuse "agw-docs/snippets/prereq-docker.md" >}}

## Сжатие ответов и распаковка запросов {#compress-responses-and-decompress-requests}

Далее вы запустите тестовое приложение httpbin как бэкенд, настроите маршрут с политикой сжатия и проверите сжатие ответов и распаковку запросов.

1. Запустите тестовое приложение httpbin в Docker. Оно слушает порт 8000 на вашем компьютере.

   ```sh
   docker run -d --name httpbin -p 8000:8080 mccutchen/go-httpbin:v2.17.0
   ```

2. Создайте файл конфигурации с политикой сжатия. Она сжимает ответы с помощью `gzip`, `brotli` или `zstd` и распаковывает тела запросов из `gzip`.

   ```yaml
   cat > config.yaml <<EOF
   # yaml-language-server: \$schema=https://agentgateway.dev/schema/config
   gateways:
     default:
       port: 3000
   routes:
   - backends:
     - host: localhost:8000
     policies:
       compression:
         response:
           compress:
             algorithms: [gzip, brotli, zstd]
         request:
           decompress:
             algorithms: [gzip]
   EOF
   ```

3. Запустите agentgateway с файлом конфигурации.

   ```sh
   agentgateway -f config.yaml
   ```

4. В другом терминале запросите ответ JSON и укажите поддержку `br` и `gzip` в заголовке `Accept-Encoding`. Клиент принимает оба алгоритма с равным приоритетом, поэтому используется первый подходящий в политике. В списке `gzip` стоит перед `brotli`, и прокси сжимает ответ с помощью `gzip`.

   ```sh
   curl -s -o /dev/null -D - http://localhost:3000/json \
     -H "Accept-Encoding: br, gzip"
   ```

   Пример вывода:

   ```console {hl_lines=[5,6]}
   HTTP/1.1 200 OK
   Access-Control-Allow-Credentials: true
   Access-Control-Allow-Origin: *
   Content-Type: application/json; charset=utf-8
   content-encoding: gzip
   vary: accept-encoding
   transfer-encoding: chunked
   ```

5. Отправьте запрос ещё раз и разрешите только `br` — обозначение Brotli в HTTP. Прокси сожмёт ответ с помощью Brotli.

   ```sh
   curl -s -o /dev/null -D - http://localhost:3000/json \
     -H "Accept-Encoding: br"
   ```

   Пример вывода:

   ```console {hl_lines=[5]}
   HTTP/1.1 200 OK
   Access-Control-Allow-Credentials: true
   Access-Control-Allow-Origin: *
   Content-Type: application/json; charset=utf-8
   content-encoding: br
   vary: accept-encoding
   transfer-encoding: chunked
   ```

6. Отправьте запрос без заголовка `Accept-Encoding`. Прокси не сожмёт ответ, поэтому в нём будет заголовок `Content-Length` и не будет `content-encoding`. Заголовок `vary: accept-encoding` сохраняется.

   ```sh
   curl -s -o /dev/null -D - http://localhost:3000/json
   ```

   Пример вывода:

   ```console {hl_lines=[5,6]}
   HTTP/1.1 200 OK
   Access-Control-Allow-Credentials: true
   Access-Control-Allow-Origin: *
   Content-Type: application/json; charset=utf-8
   Content-Length: 421
   vary: accept-encoding
   ```

7. Отправьте тело запроса, сжатое алгоритмом `gzip`, в конечную точку httpbin `/anything`, которая возвращает запрос. Прокси распакует тело, и httpbin получит декодированный JSON. Поля `data` и `json` в выводе показывают распакованное тело.

   ```sh
   echo '{"hello":"world"}' | gzip | curl -s http://localhost:3000/anything \
     -H "Content-Type: application/json" \
     -H "Content-Encoding: gzip" \
     --data-binary @-
   ```

   Пример вывода:

   ```console {hl_lines=[3,5,6,7]}
   {
     ...
     "data": "{\"hello\":\"world\"}\n",
     ...
     "json": {
       "hello": "world"
     }
   }
   ```

## Очистка {#cleanup}

Остановите agentgateway и удалите созданные ресурсы.

1. Остановите agentgateway, нажав `Ctrl+C` в терминале, где он запущен.

2. Удалите контейнер httpbin и файл конфигурации.

   ```sh
   docker rm -f httpbin
   rm config.yaml
   ```
