Ограничьте число запросов и подключений, которые клиенты могут одновременно открыть к прокси шлюза. При превышении лимита прокси сразу отклоняет новые запросы или подключения, не ставя их в очередь. Это защищает память и файловые дескрипторы прокси от исчерпания при всплеске трафика или большом числе подключений от одного клиента.

{{< conditional-text exclude-if="standalone" >}}
Оба лимита задаются в разделе `frontend` ресурса {{< reuse "agw-docs/snippets/policy.md" >}}, который применяется к Gateway. Каждый лимит учитывается отдельно для каждого порта Gateway и каждой реплики прокси. По умолчанию лимиты не заданы, поэтому число запросов и подключений не ограничено.

| Параметр | Что учитывается | Действие при превышении лимита |
| -- | -- | -- |
| `frontend.http.maxConcurrentRequests` | Выполняемые HTTP-запросы, включая запросы HTTP/1 и потоки HTTP/2. Минимальное значение — `1`. | Прокси возвращает ответ `503` с телом `request limit exceeded` и увеличивает счётчик `agentgateway_requests_shed_total`. |
| `frontend.tcp.maxConnections` | Активные клиентские подключения. Минимальное значение — `1`. | Прокси закрывает новое подключение без ответа и увеличивает счётчик `agentgateway_downstream_connections_shed_total`. |

1. Создайте ресурс {{< reuse "agw-docs/snippets/policy.md" >}}, разрешающий 2 одновременно выполняемых запроса на Gateway.

   ```yaml
   kubectl apply -f- <<EOF
   apiVersion: {{< reuse "agw-docs/snippets/api-version.md" >}}
   kind: {{< reuse "agw-docs/snippets/policy.md" >}}
   metadata:
     name: connection-limits
     namespace: {{< reuse "agw-docs/snippets/namespace.md" >}}
   spec:
     targetRefs:
     - group: gateway.networking.k8s.io
       kind: Gateway
       name: agentgateway-proxy
     frontend:
       http:
         maxConcurrentRequests: 2
   EOF
   ```

2. Отправьте 3 одновременных запроса к эндпоинту httpbin `/delay/3`, который отвечает через 3 секунды. Первые 2 запроса исчерпают лимит, и прокси сразу отклонит третий запрос с ответом `503`.

   {{< tabs >}}
   {{% tab name="Cloud Provider LoadBalancer" %}}
   ```sh
   for i in 1 2 3; do
     curl -s -o /dev/null -w "request $i: %{http_code}\n" http://$INGRESS_GW_ADDRESS:80/delay/3 -H "host: www.example.com:80" &
     sleep 0.2
   done; wait
   ```
   {{% /tab %}}
   {{% tab name="Port-forward for local testing" %}}
   ```sh
   for i in 1 2 3; do
     curl -s -o /dev/null -w "request $i: %{http_code}\n" localhost:8080/delay/3 -H "host: www.example.com" &
     sleep 0.2
   done; wait
   ```
   {{% /tab %}}
   {{< /tabs >}}

   Пример вывода:

   ```console
   request 3: 503
   request 1: 200
   request 2: 200
   ```

3. Обновите ресурс {{< reuse "agw-docs/snippets/policy.md" >}}. Задайте лимит в 1 подключение и снимите лимит на запросы. Лимит можно проверить двумя запросами.

   ```yaml
   kubectl apply -f- <<EOF
   apiVersion: {{< reuse "agw-docs/snippets/api-version.md" >}}
   kind: {{< reuse "agw-docs/snippets/policy.md" >}}
   metadata:
     name: connection-limits
     namespace: {{< reuse "agw-docs/snippets/namespace.md" >}}
   spec:
     targetRefs:
     - group: gateway.networking.k8s.io
       kind: Gateway
       name: agentgateway-proxy
     frontend:
       tcp:
         maxConnections: 1
   EOF
   ```

4. Откройте подключение с медленным запросом, а затем второе подключение. Первое исчерпает лимит, и прокси закроет второе без ответа. Curl выведет `Connection reset by peer` или, при пробросе порта, `Empty reply from server`.

   {{< tabs >}}
   {{% tab name="Cloud Provider LoadBalancer" %}}
   ```sh
   curl -s -o /dev/null -w "connection 1: %{http_code}\n" http://$INGRESS_GW_ADDRESS:80/delay/3 -H "host: www.example.com:80" &
   sleep 0.5
   curl -sS -o /dev/null -w "connection 2: %{http_code}\n" http://$INGRESS_GW_ADDRESS:80/headers -H "host: www.example.com:80"
   wait
   ```
   {{% /tab %}}
   {{% tab name="Port-forward for local testing" %}}
   ```sh
   curl -s -o /dev/null -w "connection 1: %{http_code}\n" localhost:8080/delay/3 -H "host: www.example.com" &
   sleep 0.5
   curl -sS -o /dev/null -w "connection 2: %{http_code}\n" localhost:8080/headers -H "host: www.example.com"
   wait
   ```
   {{% /tab %}}
   {{< /tabs >}}

   Пример вывода:

   ```console
   curl: (56) Recv failure: Connection reset by peer
   connection 2: 000
   connection 1: 200
   ```

5. Проверьте метрики отклонённых запросов и подключений. Метка `bind` содержит порт и имя Gateway.

   ```sh
   kubectl port-forward deployment/agentgateway-proxy -n {{< reuse "agw-docs/snippets/namespace.md" >}} 15020 & PF_PID=$!
   sleep 2
   curl -s localhost:15020/metrics | grep -E '^agentgateway_(requests|downstream_connections)_shed'
   kill $PF_PID
   ```

   Пример вывода:

   ```console
   agentgateway_downstream_connections_shed_total{bind="80/{{< reuse "agw-docs/snippets/namespace.md" >}}/agentgateway-proxy"} 1
   agentgateway_requests_shed_total{bind="80/{{< reuse "agw-docs/snippets/namespace.md" >}}/agentgateway-proxy"} 1
   ```

6. При необходимости удалите ресурс {{< reuse "agw-docs/snippets/policy.md" >}}.

   ```sh
   kubectl delete {{< reuse "agw-docs/snippets/policy.md" >}} connection-limits -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```
{{< /conditional-text >}}
{{< conditional-text include-if="standalone" >}}
Оба лимита задаются в разделе верхнего уровня `frontendPolicies` файла конфигурации. Каждый лимит учитывается отдельно для каждого порта шлюза. По умолчанию лимиты не заданы, поэтому число запросов и подключений не ограничено.

| Параметр | Что учитывается | Действие при превышении лимита |
| -- | -- | -- |
| `frontendPolicies.http.maxConcurrentRequests` | Выполняемые HTTP-запросы, включая запросы HTTP/1 и потоки HTTP/2. Минимальное значение — `1`. | Agentgateway возвращает ответ `503` с телом `request limit exceeded` и увеличивает счётчик `agentgateway_requests_shed_total`. |
| `frontendPolicies.tcp.maxConnections` | Активные клиентские подключения. Минимальное значение — `1`. | Agentgateway закрывает новое подключение без ответа и увеличивает счётчик `agentgateway_downstream_connections_shed_total`. |

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. {{< reuse "agw-docs/snippets/prereq-docker.md" >}}

## Ограничение запросов и подключений {#limits}

Поочерёдно настройте лимиты на запросы и подключения. Для каждого лимита отправьте трафик, превышающий установленное значение.

1. Запустите демонстрационное приложение httpbin в Docker. Оно прослушивает порт 8000 на вашей машине.

   ```sh
   docker run -d --name httpbin -p 8000:8080 mccutchen/go-httpbin:v2.17.0
   ```

2. Создайте файл конфигурации, разрешающий 2 одновременно выполняемых запроса.

   ```yaml
   cat > config.yaml <<EOF
   # yaml-language-server: \$schema=https://agentgateway.dev/schema/config
   frontendPolicies:
     http:
       maxConcurrentRequests: 2
   gateways:
     default:
       port: 3000
   routes:
   - backends:
     - host: localhost:8000
   EOF
   ```

3. Запустите agentgateway с этим файлом конфигурации.

   ```sh
   agentgateway -f config.yaml
   ```

4. В другом терминале отправьте 3 одновременных запроса к эндпоинту httpbin `/delay/3`, который отвечает через 3 секунды. Первые 2 запроса исчерпают лимит, и agentgateway сразу отклонит третий запрос с ответом `503`.

   ```sh
   for i in 1 2 3; do
     curl -s -o /dev/null -w "request $i: %{http_code}\n" http://localhost:3000/delay/3 &
     sleep 0.2
   done; wait
   ```

   Пример вывода:

   ```console
   request 3: 503
   request 1: 200
   request 2: 200
   ```

5. Замените раздел `frontendPolicies` в файле конфигурации приведённым ниже разделом. Он задаёт лимит в 1 подключение и снимает лимит на запросы. Agentgateway перечитывает изменившийся файл.

   ```yaml
   frontendPolicies:
     tcp:
       maxConnections: 1
   ```

6. Откройте подключение с медленным запросом, а затем второе подключение. Первое исчерпает лимит, и agentgateway закроет второе без ответа.

   ```sh
   curl -s -o /dev/null -w "connection 1: %{http_code}\n" http://localhost:3000/delay/3 &
   sleep 0.5
   curl -sS -o /dev/null -w "connection 2: %{http_code}\n" http://localhost:3000/headers
   wait
   ```

   Пример вывода:

   ```console
   curl: (56) Recv failure: Connection reset by peer
   connection 2: 000
   connection 1: 200
   ```

7. Проверьте метрики отклонённых запросов и подключений. Метка `bind` содержит порт шлюза.

   ```sh
   curl -s localhost:15020/metrics | grep -E '^agentgateway_(requests|downstream_connections)_shed'
   ```

   Пример вывода:

   ```console
   agentgateway_downstream_connections_shed_total{bind="bind/3000"} 1
   agentgateway_requests_shed_total{bind="bind/3000"} 1
   ```

## Очистка {#cleanup}

1. Остановите agentgateway, нажав `Ctrl+C` в терминале, в котором он запущен.

2. Удалите контейнер httpbin и файл конфигурации.

   ```sh
   docker rm -f httpbin
   rm config.yaml
   ```
{{< /conditional-text >}}
