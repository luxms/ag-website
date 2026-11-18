Настройте [Codex](https://chatgpt.com/codex), инструмент программирования с ИИ от OpenAI, для маршрутизации запросов через прокси agentgateway.

## Перед началом работы {#before-you-begin}

1. {{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}
2. Установите [Codex CLI](https://learn.chatgpt.com/docs/codex/cli) или [настольное приложение ChatGPT](https://chatgpt.com/download/).

Если agentgateway требует виртуальный ключ, экспортируйте учётные данные клиента перед запуском Codex. Это не ключ провайдера OpenAI, который agentgateway отправляет на стороне бэкенда.

```sh
export AGENTGATEWAY_API_KEY='<gateway-client-key>'
```

{{< reuse "agw-docs/snippets/llm-client-setup-callout.md" >}}

## Настройка agentgateway {#configure-agentgateway}

Запустите agentgateway с конфигурацией бэкенда OpenAI. Используйте `name: "*"`, чтобы передавать имя модели из каждого запроса Codex.

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x" >}}
Модель `*` подходит для шлюза, обслуживающего только OpenAI.

{{< reuse "agw-docs/snippets/model-exposure-patterns-tip.md" >}}
{{< /version >}}

{{% version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
Настройте agentgateway через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Чтобы создать такую же конфигурацию в [веб-интерфейсе]({{< link-hextra path="/documentation/setup/ui/launch-ui/" >}}), выполните следующие действия.

1. Задайте ключ API OpenAI, создайте файл конфигурации с пустым разделом `llm` и запустите agentgateway. При сохранении модели веб-интерфейс проверяет наличие переменной окружения `OPENAI_API_KEY`.

   ```sh
   export OPENAI_API_KEY='<your-api-key>'
   cat > config.yaml <<'EOF'
   llm:
     models: []
   EOF
   agentgateway -f config.yaml
   ```

2. Откройте **LLM** > **Models**, например [http://localhost:15000/ui/llm/models](http://localhost:15000/ui/llm/models), и нажмите **Add model**.
3. В раскрывающемся списке **Provider** выберите **OpenAI**.
4. В поле **Incoming model match** замените значение по умолчанию `openai/*` на `*`.
5. В поле **Provider API key** выберите **Env var** и введите `OPENAI_API_KEY`.

   {{< reuse-image src="img/ui-llm-model-passthrough.png" srcDark="img/ui-llm-model-passthrough-dark.png" alt="Панель добавления модели с провайдером OpenAI, шаблоном *, переменной окружения OPENAI_API_KEY и Incoming model в качестве исходящей модели" >}}

6. Нажмите **Save model**.

Веб-интерфейс записывает провайдера как `openai`, а не `openAI`. Agentgateway принимает оба значения.

Возможность сохранения через веб-интерфейс зависит от режима хранения. Подробнее см. [Сохранение изменений через веб-интерфейс]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/codex-config.md" >}}
{{% /tab %}}
{{< /tabs >}}
{{% /version %}}
{{% version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" %}}
{{< reuse "agw-docs/pages/agentgateway/integrations/llm-clients/codex-config.md" >}}
{{% /version %}}

> [!NOTE]
> О сопоставлении моделей по шаблонам, ограничениях частоты запросов и других настройках см. [Провайдер OpenAI]({{< link-hextra path="/integrations/llm/providers/openai" >}}).

## Подключение Codex к agentgateway {#connect-codex-to-agentgateway}

### Codex CLI

Подключите Codex к agentgateway одним из следующих способов.

{{< tabs >}}
{{% tab name="Переопределение через CLI" %}}

Чтобы переопределить базовый URL для одного запуска, задайте `model_provider`, а также `name` и `base_url` провайдера (значения `-c` имеют формат TOML).

```sh
codex -c 'model_provider="agentgateway"' \
  -c 'model_providers.agentgateway.name="OpenAI via agentgateway"' \
  -c 'model_providers.agentgateway.base_url="http://localhost:4000/v1"'
```

{{% /tab %}}
{{% tab name="Профиль" %}}

Чтобы сохранить базовый URL без изменения конфигурации Codex по умолчанию, создайте профиль. Подробнее см. [Профили Codex](https://learn.chatgpt.com/docs/config-file/config-advanced#profiles). Для собственных провайдеров поле `name` обязательно.

```sh
mkdir -p ~/.codex
cat > ~/.codex/agentgateway.config.toml <<'EOF'
model_provider = "agentgateway"

[model_providers.agentgateway]
name = "OpenAI via agentgateway"
base_url = "http://localhost:4000/v1"
wire_api = "responses"
EOF
```

Запустите Codex с профилем:

```sh
codex --profile agentgateway
```

{{% /tab %}}
{{< /tabs >}}

#### Выбор способа аутентификации клиента {#choose-a-client-authentication-method}

Codex поддерживает следующие способы аутентификации для собственного провайдера моделей. Выберите один способ и не совмещайте их.

| Способ | Настройка Codex | Применение с agentgateway |
| --- | --- | --- |
| Ключ клиента шлюза из переменной окружения | `env_key` | Проверено в этом руководстве. Codex отправляет значение переменной как bearer-токен. |
| Bearer-токен из команды | `model_providers.agentgateway.auth` | Вспомогательная программа организации выводит краткоживущий или привязанный к устройству bearer-токен. Она отвечает за получение и обновление учётных данных. |
| Аутентификация OpenAI | `requires_openai_auth = true` | Codex использует вход через ChatGPT или ключ API OpenAI при работе с прокси. Применяйте только после настройки и проверки приёма этих учётных данных в agentgateway; это руководство не настраивает такой вариант. |
| Без аутентификации клиента | Не задавайте `env_key`, `auth` и `requires_openai_auth` | Применяйте только при наличии другого доверенного средства, предотвращающего несанкционированный доступ к agentgateway. |

В отличие от Claude Desktop, у собственного провайдера Codex нет встроенных настроек произвольного издателя OIDC, идентификатора клиента или выбора между браузерным процессом и брокером. Для отправки токена Microsoft Entra ID вспомогательная команда организации должна получать и обновлять токен. Встроенного процесса Intune или Company Portal в Codex нет.

Для варианта с ключом клиента шлюза добавьте следующее поле в таблицу `model_providers.agentgateway` в профиле, пользовательской конфигурации или переопределениях CLI. Codex отправляет значение этой переменной окружения как учётные данные шлюза.

```toml
env_key = "AGENTGATEWAY_API_KEY"
```

Поддерживаемые поля аутентификации собственного провайдера и ограничения описаны в разделах [Аутентификация Codex](https://learn.chatgpt.com/docs/auth#alternative-model-providers) и [Справочник конфигурации Codex](https://learn.chatgpt.com/docs/config-file/config-reference).

#### Проверка соединения CLI {#verify-the-cli-connection}

1. Отправьте тестовый промпт через agentgateway. Для конфигурации с профилем укажите его имя:

   ```bash
   codex --profile agentgateway "Hello"
   ```

2. Убедитесь, что запрос появился в журналах agentgateway.

   Пример вывода:

   ```
   info  request gateway=default/default listener=llm route=internal/model:* endpoint=api.openai.com:443 http.method=POST http.path=/v1/responses http.status=200 protocol=llm gen_ai.operation.name=chat gen_ai.provider.name=openai duration=1687ms
   ```

> [!NOTE]
> Эта конфигурация проверена с `codex-cli 0.144.4`.

Другие параметры конфигурации описаны в [**документации Codex CLI**](https://learn.chatgpt.com/docs/codex/cli).

### Codex в настольном приложении ChatGPT {#codex-in-the-chatgpt-desktop-app}

Codex доступен в настольном приложении ChatGPT. Чтобы использовать в приложении ту же конфигурацию провайдера, создайте резервную копию пользовательской конфигурации, замените её и перезапустите настольное приложение ChatGPT:

```sh
cp ~/.codex/config.toml ~/.codex/config.toml.bak
cat > ~/.codex/config.toml <<'EOF'
model_provider = "agentgateway"

[model_providers.agentgateway]
name = "OpenAI via agentgateway"
base_url = "http://localhost:4000/v1"
wire_api = "responses"
EOF
```

Чтобы изменить файл через приложение, откройте **Settings > Configuration > Open config.toml** и примените ту же конфигурацию провайдера.

#### Проверка соединения приложения {#verify-the-app-connection}

1. Отправьте задачу из Codex в настольном приложении ChatGPT.

2. Убедитесь, что запрос появился в журналах agentgateway.

   Пример вывода:

   ```
   info  request gateway=default/default listener=llm route=internal/model:* endpoint=api.openai.com:443 http.method=POST http.path=/v1/responses http.status=200 protocol=llm gen_ai.operation.name=chat gen_ai.provider.name=openai duration=1687ms
   ```

> [!NOTE]
> Эта конфигурация проверена с настольным приложением ChatGPT версии `26.707.72221`.

Подробнее см. [**Документация приложения Codex**](https://learn.chatgpt.com/docs/environments/modes) и [**Основы конфигурации Codex**](https://learn.chatgpt.com/docs/config-file/config-basic).

Codex также обращается к `/v1/models` для получения метаданных моделей. Пока [задача agentgateway #1462](https://github.com/agentgateway/agentgateway/issues/1462) не добавит формируемый шлюзом список моделей, Codex может предупреждать об отсутствии метаданных. Это предупреждение не мешает маршрутизации трафика `/v1/responses`.

## Дальнейшие действия {#next-steps}

{{< cards >}}
  {{< card path="/integrations/llm/providers/openai" title="Провайдер OpenAI" subtitle="Полная конфигурация провайдера OpenAI" >}}
  {{< card path="/documentation/llm/prompt-guards/" title="Защита промптов" subtitle="Настройка защитных проверок запросов и ответов LLM" >}}
{{< /cards >}}
