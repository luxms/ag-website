Нормализуйте пути запросов до сопоставления маршрутов, чтобы маршруты, политики и бэкенд использовали один и тот же путь.

## О нормализации путей {#about}

Клиент может записать один и тот же путь разными способами. Например, на многих бэкендах `/%68eaders`, `//headers` и `/anything/../headers` указывают на `/headers`. Шлюз сопоставляет политики с путём в том виде, в каком его отправил клиент. Если перед обработкой запроса бэкенд декодирует или нормализует путь, клиент может обойти правило, основанное на пути. Например, правило авторизации запрещает `/headers`. Оно не совпадает с `/%68eaders`, хотя бэкенд обслуживает этот запрос по пути `/headers`.

Нормализация устраняет это расхождение. Шлюз переписывает путь до сопоставления маршрута. Нормализованный путь используют маршруты, политики авторизации и ограничения частоты запросов, а также запрос, который поступает на бэкенд. В журнале доступа сохраняется исходный путь клиента.

{{< conditional-text exclude-if="standalone" >}}
Чтобы включить нормализацию, перечислите правила в поле `frontend.http.normalize` ресурса {{< reuse "agw-docs/snippets/policy.md" >}}, который применяется к Gateway. Правила действуют на все запросы к этому Gateway.

| Правило | Действие | Пример |
| -- | -- | -- |
| `MergeSlash` | Заменяет несколько косых черт подряд одной. Обратная косая черта (`\`) тоже считается разделителем. | `//headers` преобразуется в `/headers`. |
| `DotSegment` | Обрабатывает сегменты `.` и `..`. Последовательность `%2E` считается символом `.`, а обратная косая черта — разделителем. Правило игнорирует параметры у таких сегментов, например `;x` в `..;x`. | `/anything/../headers` преобразуется в `/headers`. |
| `DecodeUnreserved` | Декодирует незарезервированные символы `A-Z`, `a-z`, `0-9`, `-`, `.`, `_` и `~`. Остальные символы остаются в закодированном виде. | `/%68eaders` преобразуется в `/headers`. |
| `RejectEscapedSlash` | Отклоняет путь с закодированной косой чертой `%2F` или `%5C` с ответом `400`. Если бэкенд ожидает закодированные косые черты в сегменте пути, не используйте это правило. Несовместимо с `UnescapeSlash`. | Для `/anything/..%2Fheaders` возвращается `400`. |
| `UnescapeSlash` | Декодирует `%2F` и `%5C` в `/`. Несовместимо с `RejectEscapedSlash`. | `/anything%2Fheaders` преобразуется в `/anything/headers`. |
{{< /conditional-text >}}
{{< conditional-text include-if="standalone" >}}
Чтобы включить нормализацию, перечислите правила в поле `frontendPolicies.http.normalize` файла конфигурации. Правила действуют на все запросы ко всем шлюзам.

| Правило | Действие | Пример |
| -- | -- | -- |
| `mergeSlash` | Заменяет несколько косых черт подряд одной. Обратная косая черта (`\`) тоже считается разделителем. | `//headers` преобразуется в `/headers`. |
| `dotSegment` | Обрабатывает сегменты `.` и `..`. Последовательность `%2E` считается символом `.`, а обратная косая черта — разделителем. Правило игнорирует параметры у таких сегментов, например `;x` в `..;x`. | `/anything/../headers` преобразуется в `/headers`. |
| `decodeUnreserved` | Декодирует незарезервированные символы `A-Z`, `a-z`, `0-9`, `-`, `.`, `_` и `~`. Остальные символы остаются в закодированном виде. | `/%68eaders` преобразуется в `/headers`. |
| `rejectEscapedSlash` | Отклоняет путь с закодированной косой чертой `%2F` или `%5C` с ответом `400`. Если бэкенд ожидает закодированные косые черты в сегменте пути, не используйте это правило. Несовместимо с `unescapeSlash`. | Для `/anything/..%2Fheaders` возвращается `400`. |
| `unescapeSlash` | Декодирует `%2F` и `%5C` в `/`. Несовместимо с `rejectEscapedSlash`. | `/anything%2Fheaders` преобразуется в `/anything/headers`. |
{{< /conditional-text >}}

Порядок применения правил фиксирован и не зависит от порядка в списке. Шлюз сначала декодирует или отклоняет закодированные символы, затем объединяет косые черты и в конце обрабатывает сегменты с точками.

Если задано хотя бы одно правило, кроме объединения косых черт, шлюз также проверяет каждый закодированный символ пути. Путь с недопустимой последовательностью, например `%zz`, или с закодированным нулевым символом `%00` отклоняется с ответом `400` и телом `invalid request`.

> [!NOTE]
> Имена правил в ресурсах Kubernetes имеют формат TitleCase, например `MergeSlash`, а в файле автономной конфигурации — camelCase, например `mergeSlash`. Имя с неверным регистром не проходит проверку.

{{< conditional-text exclude-if="standalone" >}}
{{< reuse "agw-docs/snippets/agentgateway/prereq.md" >}}

## Нормализация путей запросов {#normalize}

Создайте политику авторизации, запрещающую доступ по определённому пути, и отправьте запрос к его закодированному варианту, который обходит политику. Включите нормализацию и убедитесь, что шлюз применяет политику ко всем вариантам пути.

1. Создайте ресурс {{< reuse "agw-docs/snippets/policy.md" >}}, запрещающий запросы к пути `/headers` приложения httpbin.

   ```yaml
   kubectl apply -f- <<EOF
   apiVersion: {{< reuse "agw-docs/snippets/api-version.md" >}}
   kind: {{< reuse "agw-docs/snippets/policy.md" >}}
   metadata:
     name: deny-headers
     namespace: httpbin
   spec:
     targetRefs:
     - group: gateway.networking.k8s.io
       kind: HTTPRoute
       name: httpbin
     traffic:
       authorization:
         action: Deny
         policy:
           matchExpressions:
           - "request.path.startsWith('/headers')"
   EOF
   ```

2. Отправьте запросы к `/headers` и `/%68eaders`, то есть к `/headers` с закодированной буквой `h`. Параметр `--path-as-is` запрещает curl изменять путь. Шлюз отклоняет запрос к `/headers` с ответом `403`. Запрос к `/%68eaders` не совпадает с политикой, поэтому шлюз передаёт его дальше. httpbin декодирует путь и возвращает ответ для `/headers`.

   {{< tabs >}}
   {{% tab name="Cloud Provider LoadBalancer" %}}
   ```sh
   for p in /headers /%68eaders; do
     echo "$p $(curl -s --path-as-is -o /dev/null -w '%{http_code}' http://$INGRESS_GW_ADDRESS:80$p -H 'host: www.example.com:80')"
   done
   ```
   {{% /tab %}}
   {{% tab name="Port-forward for local testing" %}}
   ```sh
   for p in /headers /%68eaders; do
     echo "$p $(curl -s --path-as-is -o /dev/null -w '%{http_code}' localhost:8080$p -H 'host: www.example.com')"
   done
   ```
   {{% /tab %}}
   {{< /tabs >}}

   Пример вывода:

   ```console
   /headers 403
   /%68eaders 200
   ```

3. Создайте ресурс {{< reuse "agw-docs/snippets/policy.md" >}}, включающий нормализацию пути на Gateway.

   ```yaml
   kubectl apply -f- <<EOF
   apiVersion: {{< reuse "agw-docs/snippets/api-version.md" >}}
   kind: {{< reuse "agw-docs/snippets/policy.md" >}}
   metadata:
     name: path-normalization
     namespace: {{< reuse "agw-docs/snippets/namespace.md" >}}
   spec:
     targetRefs:
     - group: gateway.networking.k8s.io
       kind: Gateway
       name: agentgateway-proxy
     frontend:
       http:
         normalize:
         - MergeSlash
         - DotSegment
         - DecodeUnreserved
         - RejectEscapedSlash
   EOF
   ```

   | Параметр | Описание |
   | -- | -- |
   | `spec.targetRefs` | Gateway, к которому применяется нормализация. Политика с разделом `frontend` должна ссылаться на Gateway. Ссылка на маршрут не проходит проверку. |
   | `spec.frontend.http.normalize` | Правила нормализации: от 1 до 5 уникальных значений. В этом примере шлюз обрабатывает закодированные символы, повторяющиеся косые черты и сегменты с точками и отклоняет закодированные косые черты. |

4. Отправьте запросы к разным вариантам пути `/headers`. Шлюз нормализует каждый путь перед применением политики авторизации, поэтому запросы отклоняются с ответом `403`. Для путей с закодированной косой чертой или нулевым символом возвращается `400`.

   {{< tabs >}}
   {{% tab name="Cloud Provider LoadBalancer" %}}
   ```sh
   for p in /headers /%68eaders //headers /anything/../headers /anything/..%2Fheaders /head%00ers; do
     echo "$p $(curl -s --path-as-is -o /dev/null -w '%{http_code}' http://$INGRESS_GW_ADDRESS:80$p -H 'host: www.example.com:80')"
   done
   ```
   {{% /tab %}}
   {{% tab name="Port-forward for local testing" %}}
   ```sh
   for p in /headers /%68eaders //headers /anything/../headers /anything/..%2Fheaders /head%00ers; do
     echo "$p $(curl -s --path-as-is -o /dev/null -w '%{http_code}' localhost:8080$p -H 'host: www.example.com')"
   done
   ```
   {{% /tab %}}
   {{< /tabs >}}

   Пример вывода:

   ```console
   /headers 403
   /%68eaders 403
   //headers 403
   /anything/../headers 403
   /anything/..%2Fheaders 400
   /head%00ers 400
   ```

## Очистка {#cleanup}

{{< reuse "agw-docs/snippets/cleanup.md" >}}

```sh
kubectl delete {{< reuse "agw-docs/snippets/policy.md" >}} deny-headers -n httpbin
kubectl delete {{< reuse "agw-docs/snippets/policy.md" >}} path-normalization -n {{< reuse "agw-docs/snippets/namespace.md" >}}
```
{{< /conditional-text >}}
{{< conditional-text include-if="standalone" >}}
## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. {{< reuse "agw-docs/snippets/prereq-docker.md" >}}

## Нормализация путей запросов {#normalize}

Настройте маршрут с правилом авторизации, запрещающим доступ по определённому пути, и отправьте запрос к его закодированному варианту, который обходит правило. Включите нормализацию и убедитесь, что agentgateway применяет правило ко всем вариантам пути.

1. Запустите демонстрационное приложение httpbin в Docker. Оно прослушивает порт 8000 на вашей машине.

   ```sh
   docker run -d --name httpbin -p 8000:8080 mccutchen/go-httpbin:v2.17.0
   ```

2. Создайте файл конфигурации с маршрутом к приложению httpbin. Правило авторизации для маршрута запрещает запросы к пути `/headers`.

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
       authorization:
         rules:
         - deny: 'request.path.startsWith("/headers")'
   EOF
   ```

3. Запустите agentgateway с этим файлом конфигурации.

   ```sh
   agentgateway -f config.yaml
   ```

4. В другом терминале отправьте запросы к `/headers` и `/%68eaders`, то есть к `/headers` с закодированной буквой `h`. Параметр `--path-as-is` запрещает curl изменять путь. Agentgateway отклоняет запрос к `/headers` с ответом `403`. Запрос к `/%68eaders` не совпадает с правилом, поэтому agentgateway передаёт его дальше. httpbin декодирует путь и возвращает ответ для `/headers`.

   ```sh
   for p in /headers /%68eaders; do
     echo "$p $(curl -s --path-as-is -o /dev/null -w '%{http_code}' http://localhost:3000$p)"
   done
   ```

   Пример вывода:

   ```console
   /headers 403
   /%68eaders 200
   ```

5. Добавьте раздел `frontendPolicies` в начало файла конфигурации. Agentgateway перечитывает изменившийся файл.

   ```yaml
   frontendPolicies:
     http:
       normalize: [mergeSlash, dotSegment, decodeUnreserved, rejectEscapedSlash]
   ```

   | Параметр | Описание |
   | -- | -- |
   | `frontendPolicies.http.normalize` | Правила нормализации запросов ко всем шлюзам. В этом примере шлюз обрабатывает закодированные символы, повторяющиеся косые черты и сегменты с точками и отклоняет закодированные косые черты. |

6. Отправьте запросы к разным вариантам пути `/headers`. Agentgateway нормализует каждый путь перед применением правила авторизации, поэтому запросы отклоняются с ответом `403`. Для путей с закодированной косой чертой или нулевым символом возвращается `400`.

   ```sh
   for p in /headers /%68eaders //headers /anything/../headers /anything/..%2Fheaders /head%00ers; do
     echo "$p $(curl -s --path-as-is -o /dev/null -w '%{http_code}' http://localhost:3000$p)"
   done
   ```

   Пример вывода:

   ```console
   /headers 403
   /%68eaders 403
   //headers 403
   /anything/../headers 403
   /anything/..%2Fheaders 400
   /head%00ers 400
   ```

## Очистка {#cleanup}

1. Остановите agentgateway, нажав `Ctrl+C` в терминале, в котором он запущен.

2. Удалите контейнер httpbin и файл конфигурации.

   ```sh
   docker rm -f httpbin
   rm config.yaml
   ```
{{< /conditional-text >}}
