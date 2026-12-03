---
title: Подключение к агенту
weight: 10
description: "Маршрутизируйте запросы к A2A-серверам и безопасно предоставляйте доступ к их навыкам через agentgateway."
---

Проксируйте запросы к агенту, который использует протокол взаимодействия между агентами (A2A).

{{< reuse "agw-docs/snippets/kgateway-callout.md" >}}

## Перед началом {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. {{< reuse "agw-docs/snippets/prereq-uv.md" >}}

## Настройка agentgateway {#agentgateway}

Создайте agentgateway для проксирования запросов к агенту ADK, который вы создадите далее.

1. Создайте конфигурацию слушателя и цели для agentgateway. В этом примере используются следующие настройки:
   * **Слушатель**: HTTP-слушатель настроен для протокола A2A и открыт на порту 3000.
   * **Бэкенд**: agentgateway обращается к бэкенду на локальном порту 9999, который вы создадите на следующем этапе.
   ```yaml
   cat <<EOF > config.yaml
   {{< github url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.8.0/examples/traffic-a2a/config.yaml" >}}
   EOF
   ```

2. Запустите agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```

## Настройка агента ADK {#hello-world-agent}

В следующих шагах используется [репозиторий примеров A2A](https://github.com/a2aproject/a2a-samples).

1. Клонируйте репозиторий примеров A2A.
   ```sh
   git clone https://github.com/a2aproject/a2a-samples.git
   ```

2. Запустите агент Hello World. Флаг `--with-requirements` устанавливает A2A SDK версии 1.x, закреплённой в файле `requirements.txt` примера. Без этого флага `uv` использует устаревшую версию SDK из файла блокировки репозитория примеров, с которой пример не работает.

   ```sh
   uv run --directory a2a-samples/samples/python/agents/helloworld --with-requirements requirements.txt .
   ```

## Проверка подключения A2A {#verify}

1. В другом терминале получите карточку агента через agentgateway.

   ```sh
   curl localhost:3000/.well-known/agent-card.json | jq
   ```

   Пример вывода: в списке `supportedInterfaces` поле `url` переписано и указывает на agentgateway вместо агента на порту 9999.

   ```json
   {
     "name": "Hello World Agent",
     "description": "Just a hello world agent",
     "supportedInterfaces": [
       {
         "url": "http://localhost:3000/",
         "protocolBinding": "JSONRPC",
         "protocolVersion": "1.0"
       }
     ],
     "version": "0.0.1",
     "capabilities": {
       "streaming": true,
       "extendedAgentCard": true
     },
     "defaultInputModes": [
       "text/plain"
     ],
     "defaultOutputModes": [
       "text/plain"
     ],
     "skills": [
       {
         "id": "echo_bot",
         "name": "Echo Bot",
         "description": "An example agent that acknowledges client request and responds with a \"Hello World\" message.",
         "tags": [
           "a2a",
           "echo-example"
         ],
         "examples": [
           "hi",
           "how are you"
         ],
         "inputModes": [
           "text/plain"
         ],
         "outputModes": [
           "text/plain"
         ]
       }
     ]
   }
   ```

2. Отправьте сообщение агенту через agentgateway. Запрос использует метод `SendMessage` привязки A2A JSON-RPC. Заголовок `A2A-Version` выбирает версию 1.0 протокола A2A, которую требует агент.

   ```sh
   curl -s -X POST http://localhost:3000/ \
     -H 'content-type: application/json' \
     -H 'A2A-Version: 1.0' \
     -d '{
       "jsonrpc": "2.0",
       "id": "1",
       "method": "SendMessage",
       "params": {
         "message": {
           "role": "ROLE_USER",
           "messageId": "msg-1",
           "parts": [{"text": "hi"}]
         }
       }
     }' | jq
   ```

   Пример вывода: агент завершает задачу и возвращает ответ `Hello, World!` в списке `artifacts`.

   ```json
   {
     "result": {
       "task": {
         "id": "a8f83882-6ee1-4983-a6d9-eeb4c3f1cdd5",
         "contextId": "4af1dc3c-c394-42d7-8c0c-a4d31b2554cc",
         "status": {
           "state": "TASK_STATE_COMPLETED",
           "message": {
             "messageId": "334d864d-7767-4cc7-ab38-557ea34c8621",
             "role": "ROLE_AGENT",
             "parts": [
               {
                 "text": "Request is completed!"
               }
             ]
           },
           "timestamp": "2026-10-28T12:46:21.057191Z"
         },
         "artifacts": [
           {
             "artifactId": "78c6809b-02a7-4c47-8a3d-5ce4226246a0",
             "parts": [
               {
                 "text": "Hello, World! I have received your request (hi)",
                 "mediaType": "text/plain"
               }
             ]
           }
         ],
         "history": [
           {
             "messageId": "msg-1",
             "contextId": "4af1dc3c-c394-42d7-8c0c-a4d31b2554cc",
             "taskId": "a8f83882-6ee1-4983-a6d9-eeb4c3f1cdd5",
             "role": "ROLE_USER",
             "parts": [
               {
                 "text": "hi"
               }
             ]
           },
           {
             "messageId": "4ee0efa3-5a5b-4957-8f2e-272d46e88f92",
             "role": "ROLE_AGENT",
             "parts": [
               {
                 "text": "Processing request..."
               }
             ]
           }
         ]
       }
     },
     "id": "1",
     "jsonrpc": "2.0"
   }
   ```

3. В терминале с запущенным agentgateway убедитесь, что появилось сообщение журнала о запросе. Поле `a2a.method` содержит метод `SendMessage`, а `a2a.task.state` — итоговое состояние задачи.

   ```json
   {"level":"info","time":"2026-10-28T12:46:21.057969Z","scope":"request","gateway":"default/default","listener":"listener0","route":"default/route0","endpoint":"localhost:9999","src.addr":"127.0.0.1:43998","http.method":"POST","http.host":"localhost","http.path":"/","http.version":"HTTP/1.1","http.status":200,"protocol":"a2a","a2a.method":"SendMessage","a2a.response.outcome":"success","a2a.result.kind":"task","a2a.task.state":"TASK_STATE_COMPLETED","a2a.context.id":"4af1dc3c-c394-42d7-8c0c-a4d31b2554cc","duration":"1ms","backend":{"name":"/default/default/bind/3000/listener0/default/route0/backend0","endpoint":"localhost:9999","type":"static","protocol":"a2a"}}
   ```

## Просмотр маршрута A2A в веб-интерфейсе {#ui}

Веб-интерфейс agentgateway показывает слушатель и маршрут, обслуживающие трафик A2A. Для отправки запросов самому агенту используйте инструкции предыдущего раздела.

1. Откройте [веб-интерфейс agentgateway на порту 15000](http://localhost:15000/ui/).

2. В навигационном меню раздела **Traffic** нажмите **Routes**. Убедитесь, что отображается маршрут слушателя A2A с бэкендом агента ADK на `localhost:9999`.

   {{< reuse-image-light src="img/ui-a2a-route.png" >}}
   {{< reuse-image-dark srcDark="img/ui-a2a-route-dark.png" >}}

3. Нажмите **Gateways**, чтобы просмотреть шлюз, обслуживающий трафик A2A на порту 3000.

   {{< reuse-image-light src="img/ui-a2a-listener.png" >}}
   {{< reuse-image-dark srcDark="img/ui-a2a-listener-dark.png" >}}
