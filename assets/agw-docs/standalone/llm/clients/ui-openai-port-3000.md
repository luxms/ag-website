Чтобы создать такую же конфигурацию в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия.

1. Задайте ключ API OpenAI, создайте файл конфигурации с пустым разделом `llm` и запустите agentgateway. При сохранении модели веб-интерфейс проверит наличие переменной окружения `OPENAI_API_KEY`.

   ```sh
   export OPENAI_API_KEY='<your-api-key>'
   cat > config.yaml <<'EOF'
   llm:
     models: []
   EOF
   agentgateway -f config.yaml
   ```

2. Добавьте модель.
   1. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
   2. В раскрывающемся списке **Provider** выберите **OpenAI**.
   3. В поле **Incoming model match** замените значение по умолчанию `openai/*` на `*`.
   4. В поле **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`.

      {{< reuse-image src="img/ui-llm-model-passthrough.png" srcDark="img/ui-llm-model-passthrough-dark.png" alt="Панель добавления модели с провайдером OpenAI, шаблоном * для входящих запросов и ключом API из переменной окружения OPENAI_API_KEY" >}}

   5. Нажмите **Save model**.
3. Настройте обслуживание трафика LLM на порту `3000`.
   1. Откройте страницу **Gateway Overview**, например [http://localhost:15000/ui/](http://localhost:15000/ui/).
   2. В строке **LLM** нажмите **Settings**.
   3. Введите `3000` в поле **Port** и нажмите **Save settings**.

      {{< reuse-image src="img/ui-llm-settings-port.png" srcDark="img/ui-llm-settings-port-dark.png" alt="Панель LLM Settings с портом привязки шлюза 3000 и кнопкой Save settings" >}}

Веб-интерфейс записывает то же устаревшее поле `llm.port`, что и вкладка **Файл конфигурации**, а также пустой список `llm.gateways`. Если в конфигурации заданы `gateways`, панель **Settings** показывает список **Gateway** вместо **Port** и привязывает трафик LLM к выбранному шлюзу. Веб-интерфейс также записывает провайдера как `openai`, а не `openAI`. Agentgateway принимает оба значения.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
