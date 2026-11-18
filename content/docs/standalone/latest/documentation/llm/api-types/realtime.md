---
title: OpenAI Realtime
weight: 40
description: Проксируйте WebSocket-трафик OpenAI Realtime API и учитывайте использование токенов.
---

Проксируйте трафик OpenAI Realtime API через agentgateway для учёта токенов и наблюдаемости взаимодействий по WebSocket.

## Об API {#about}

[OpenAI Realtime API](https://developers.openai.com/api/docs/guides/realtime) использует соединения WebSocket для мультимодальных взаимодействий с низкой задержкой. Agentgateway проксирует эти соединения и разбирает события `response.done`, извлекая данные об использовании входных, выходных и кэшированных токенов.

Для учёта токенов запретите клиенту и серверу согласовывать сжатие кадров WebSocket. При наличии заголовка `sec-websocket-extensions: permessage-deflate` кадры сжимаются, и agentgateway не может разобрать данные использования токенов. Удалите этот заголовок из запроса, чтобы кадры оставались несжатыми и доступными для разбора.

> [!NOTE]
> Тип маршрута `realtime` поддерживает учёт токенов и наблюдаемость. Проверки промптов работают для WebSocket-трафика только при включённых потоковых защитных проверках, причём применяется только действие `reject`. Другие политики LLM, такие как обогащение промптов и ограничение частоты на основе тела запроса, не поддерживаются для WebSocket. Подробнее см. [Потоковые защитные проверки]({{< link-hextra path="/documentation/llm/prompt-guards/overview/#streaming-guardrails" >}}).

## Перед началом работы {#before-you-begin}

[Установите исполняемый файл `agentgateway`]({{< link-hextra path="/documentation/setup/install/binary/">}}).

## Шаг 1: настройка маршрута Realtime {#step-1-configure-the-realtime-route}

Настройте agentgateway с типом маршрута `realtime` и преобразованием, удаляющим заголовок `sec-websocket-extensions`.

1. Создайте или обновите `config.yaml`. Сопоставьте путь `/v1/realtime` с типом маршрута `realtime` и удалите заголовок `sec-websocket-extensions`, чтобы исключить сжатие кадров WebSocket.

   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
   routes:
   - matches:
     - path:
         pathPrefix: "/v1/realtime"
     backends:
     - ai:
         name: openai
         provider:
           openAI: {}
     policies:
       ai:
         routes:
           "/v1/realtime": "realtime"
       backendAuth:
         key: "$OPENAI_API_KEY"
       transformations:
         request:
           remove:
           - sec-websocket-extensions
   - backends:
     - ai:
         name: openai
         provider:
           openAI:
             model: gpt-4
     policies:
       ai:
         routes:
           "/v1/chat/completions": "completions"
           "*": "passthrough"
       backendAuth:
         key: "$OPENAI_API_KEY"
   EOF
   ```

2. Запустите прокси agentgateway с вашей конфигурацией.

   ```sh
   agentgateway -f config.yaml
   ```

## Шаг 2: отправка запроса Realtime {#step-2-send-a-realtime-request}

Отправьте запрос в OpenAI Realtime API через agentgateway с помощью клиента WebSocket. Realtime API использует WebSocket, поэтому обычные инструменты HTTP, такие как `curl`, не подходят. Используйте клиент [`websocat`](https://github.com/vi/websocat), [`wscat`](https://github.com/websockets/wscat) или собственное приложение.

Подключитесь к `ws://localhost:3000/v1/realtime?model=gpt-4o-realtime-preview` и отправьте следующие [события клиента](https://developers.openai.com/api/docs/guides/realtime) как сообщения JSON.

1. Создайте элемент диалога с текстовым сообщением.

   ```json
   {"type":"conversation.item.create","item":{"type":"message","role":"user","content":[{"type":"input_text","text":"Say hello in one word."}]}}
   ```

2. Запросите текстовый ответ.

   ```json
   {"type":"response.create","response":{"modalities":["text"]}}
   ```

3. Найдите событие `response.done` в выводе сервера. Оно содержит данные использования токенов, которые agentgateway извлекает для метрик.

   ```json
   {"type":"response.done","response":{...,"usage":{"total_tokens":225,"input_tokens":150,"output_tokens":75}}}
   ```

## Шаг 3: проверка учёта токенов {#step-3-verify-token-tracking}

После завершения запроса Realtime убедитесь, что agentgateway записал метрики использования токенов.

1. Откройте [конечную точку метрик](http://localhost:15020/metrics) agentgateway.
2. Найдите метрику `agentgateway_gen_ai_client_token_usage`. Она содержит метки типа токенов (`input` или `output`) и использованной модели.

Подробнее о метриках и наблюдаемости LLM см. [Наблюдение за трафиком]({{< link-hextra path="/documentation/llm/observability/" >}}).
