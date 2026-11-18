---
title: Аудио
weight: 37
description: Отправляйте запросы транскрибирования, перевода и синтеза речи через agentgateway и учитывайте объём аудио и его стоимость.
---

Аудио-API, совместимые с OpenAI, преобразуют аудио в текст, переводят аудио в английский текст и синтезируют речь из текста.

## Об API {#about}

Agentgateway распознаёт следующие пути аудио-API в конфигурации `llm`. Он читает модель из запроса, направляет запрос соответствующей модели и учитывает операцию, использование и стоимость.

| Путь API | `gen_ai.operation.name` | Использование и стоимость |
|----------|-------------------------|----------------|
| `/v1/audio/transcriptions` | `transcription` | Продолжительность аудио читается из поля ответа `usage.seconds`, `usage.prompt_audio_seconds` или поля верхнего уровня `duration`. |
| `/v1/audio/translations` | `transcription` | Аналогично транскрибированию. |
| `/v1/audio/speech` | `speech` | Не учитываются. Ответ содержит двоичное аудио без полей использования, поэтому для запроса нет данных об использовании и стоимости. |

Запросы транскрибирования и перевода передают аудиофайл как multipart-данные формы. Agentgateway читает поле формы `model` и переписывает его, если модели соответствует другое имя у провайдера. Остальные поля формы, включая загруженный файл, передаются без изменений.

Продолжительность аудио доступна как `llm.audioSeconds` в выражениях CEL и как `gen_ai.usage.audio_seconds` в журналах доступа и трассировках. Для расчёта стоимости задайте модели ставку `perAudioMinute` в долларах США за минуту в каталоге цен моделей. Стоимость аудио равна продолжительности в минутах, умноженной на ставку. Встроенный каталог содержит поминутные ставки для некоторых моделей транскрибирования OpenAI, например `whisper-1`. Для других моделей или договорных цен добавьте собственную ставку. Подробнее см. [Учёт стоимости]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}).

## Транскрибирование аудио и учёт стоимости {#transcribe}

1. Создайте наложение каталога с договорной ценой `whisper-1` в `$0.005` за минуту аудио. Во встроенном каталоге ставка этой модели составляет `$0.006`, поэтому наложение переопределит её. Такой же формат подходит для модели, цены которой нет во встроенном каталоге.

   ```sh
   cat <<'EOF' > audio-costs.json
   {
     "providers": {
       "openai": {
         "models": {
           "whisper-1": {
             "rates": { "perAudioMinute": "0.005" }
           }
         }
       }
     }
   }
   EOF
   ```

2. Создайте файл конфигурации с моделями транскрибирования и синтеза речи. Журнал доступа дополнится продолжительностью аудио, его стоимостью и применённой ставкой.

   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   config:
     modelCatalog:
     - file: ./audio-costs.json
   frontendPolicies:
     accessLog:
       add:
         audio_seconds: llm.audioSeconds
         audio_cost: llm.cost.audioDuration
         audio_rate: llm.costRates.perAudioMinute
   llm:
     models:
     - name: whisper-1
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
     - name: tts-1
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   EOF
   ```

3. Запустите agentgateway с файлом конфигурации.

   ```sh
   agentgateway -f config.yaml
   ```

   Пример вывода:

   ```console
   info	llm::catalog	model catalog loaded	...
   info	llm::catalog	watching model catalog files	count=1
   info	state_manager	loaded config from File("config.yaml")
   ```

4. В другом терминале отправьте запрос транскрибирования с аудиофайлом, например `audio.mp3`.

   ```sh
   curl http://localhost:4000/v1/audio/transcriptions \
     -F model=whisper-1 \
     -F file=@audio.mp3
   ```

   Пример вывода:

   ```json
   {"text":"Hello from agentgateway.","usage":{"type":"duration","seconds":90}}
   ```

5. Проверьте журнал доступа в терминале, где запущен agentgateway. Запись содержит операцию `transcription`, продолжительность аудио и стоимость. При длительности 90 секунд и ставке `$0.005` за минуту стоимость составит `$0.0075`. Это подтверждает, что ставка наложения заменила встроенную ставку `$0.006`.

   ```console
   info	request ... http.path=/v1/audio/transcriptions http.status=200 protocol=llm gen_ai.operation.name=transcription gen_ai.provider.name=openai gen_ai.request.model=whisper-1 agw.ai.original_model=whisper-1 agw.ai.usage.cost.total=0.0075 gen_ai.usage.audio_seconds=90 ... audio_seconds=90 audio_cost=0.0075 audio_rate=0.005
   ```

6. Отправьте запрос синтеза речи и сохраните аудио в файл.

   ```sh
   curl http://localhost:4000/v1/audio/speech \
     -H "Content-Type: application/json" \
     -d '{"model": "tts-1", "input": "Hello from agentgateway.", "voice": "alloy"}' \
     --output speech.mp3
   ```

   Журнал доступа фиксирует операцию `speech`. В записи нет полей использования и стоимости, поскольку ответ представляет собой двоичное аудио.

   ```console
   info	request ... http.path=/v1/audio/speech http.status=200 protocol=llm gen_ai.operation.name=speech gen_ai.provider.name=openai gen_ai.request.model=tts-1 agw.ai.original_model=tts-1 duration=1ms
   ```

Для маршрутизации аудиопутей через бэкенд AI в `routes` вместо `llm.models` задайте `detect` для каждого пути в `policies.ai.routes`. Маршрут `detect` учитывает те же операцию, использование и стоимость. Маршрут `passthrough` не учитывает их. Подробнее о типах маршрутов см. [Сквозная передача]({{< link-hextra path="/documentation/llm/api-types/passthrough/" >}}).
