Настройте [Ollama](https://ollama.com/) для обслуживания локальных моделей через agentgateway. Agentgateway 1.3 содержит встроенный провайдер `ollama` и автоматически использует `http://localhost:11434/v1`, если вы не переопределили адрес.

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

2. Установите [Ollama](https://ollama.com/download).

3. Убедитесь, что локально загружена хотя бы одна модель.

   ```sh
   ollama list
   ```

   Если моделей нет, загрузите модель.

   ```sh
   ollama pull llama3.2
   ```

## Настройка agentgateway {#configure-agentgateway}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Настройте agentgateway через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы создать такую же конфигурацию в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия.

1. Создайте файл конфигурации с пустым разделом `llm` и запустите agentgateway.

   ```sh
   cat > config.yaml <<'EOF'
   llm:
     models: []
   EOF
   agentgateway -f config.yaml
   ```

2. Добавьте модель.
   1. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
   2. В списке **Provider** выберите **Ollama**.
   3. Оставьте значение по умолчанию `ollama/*` в поле **Incoming model match**.
   4. Оставьте **Unset** в поле **Provider API key**.
   5. Если Ollama доступен не по адресу `http://localhost:11434/v1`, введите **Base URL**, например `http://192.168.1.20:11434/v1`. Иначе оставьте поле пустым.
   6. В поле **Outgoing model** выберите **Explicit** и введите `llama3.2`.

      {{< reuse-image src="img/ui-llm-add-model-ollama-prefix.png" srcDark="img/ui-llm-add-model-ollama-prefix-dark.png" alt="Панель добавления модели с провайдером Ollama, шаблоном ollama/* для входящих запросов, без ключа API провайдера и с явно заданной исходящей моделью llama3.2" >}}

   7. Нажмите **Save model**.
3. Настройте обслуживание трафика LLM на порту `3000`.
   1. Откройте страницу **Gateway Overview**, например [http://localhost:15000/ui/](http://localhost:15000/ui/).
   2. В строке **LLM** нажмите **Settings**.
   3. Введите `3000` в поле **Port** и нажмите **Save settings**.

      {{< reuse-image src="img/ui-llm-settings-port.png" srcDark="img/ui-llm-settings-port-dark.png" alt="Панель LLM Settings с портом привязки шлюза 3000 и кнопкой Save settings" >}}

Веб-интерфейс записывает то же устаревшее поле `llm.port`, что и вкладка **Файл конфигурации**, а также пустой список `llm.gateways`. Если в конфигурации заданы `gateways`, панель **Settings** показывает список **Gateway** вместо **Port** и привязывает трафик LLM к выбранному шлюзу.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/pages/agentgateway/llm/providers/ollama-standalone-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/pages/agentgateway/llm/providers/ollama-standalone-config-1.6-earlier.md" >}}
{{% /version %}}

## Проверка конфигурации {#test-the-configuration}

Отправьте запрос, чтобы проверить маршрутизацию agentgateway в Ollama.

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Имя модели в запросе должно начинаться с префикса `ollama/`. Поскольку в конфигурации задан `params.model`, все запросы направляются в `llama3.2`.

```sh
curl http://localhost:3000/v1/chat/completions \
  -H "content-type: application/json" \
  -d '{
    "model": "ollama/llama3.2",
    "messages": [
      {
        "role": "user",
        "content": "Explain Ollama in one sentence."
      }
    ]
  }' | jq
```
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Имя модели в запросе должно соответствовать модели, уже загруженной командой `ollama pull`.

```sh
curl http://localhost:3000/v1/chat/completions \
  -H "content-type: application/json" \
  -d '{
    "model": "llama3.2",
    "messages": [
      {
        "role": "user",
        "content": "Explain Ollama in one sentence."
      }
    ]
  }' | jq
```
{{% /version %}}

## Устранение неполадок {#troubleshooting}

### Отказ в соединении {#connection-refused}

**Что происходит:**

Запросы к agentgateway возвращают ответ 503 или ошибку отказа в соединении.

**Причина:**

Ollama не запущен, слушает другой адрес или `params.baseUrl` указывает неверную конечную точку.

**Как исправить:**

1. Проверьте прямую доступность Ollama.

   ```sh
   curl http://localhost:11434/api/version
   ```

2. Если Ollama не запущен, запустите его.

   ```sh
   ollama serve
   ```

3. Если вы задали `params.baseUrl`, убедитесь, что он содержит префикс `/v1` Ollama.

### Модель не найдена {#model-not-found}

**Что происходит:**

В ответе возвращается ошибка отсутствующей модели.

**Причина:**

Запрошенная модель не загружена в локальный экземпляр Ollama.

**Как исправить:**

1. Выведите список доступных моделей.

   ```sh
   ollama list
   ```

2. Загрузите отсутствующую модель.

   ```sh
   ollama pull llama3.2
   ```
