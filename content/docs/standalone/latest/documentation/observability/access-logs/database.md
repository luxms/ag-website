---
title: Хранение журналов в базе данных
weight: 30
description: "Сохраняйте журналы доступа agentgateway в SQLite или PostgreSQL для аналитики веб-интерфейса и запросов к истории журналов."
aliases:
  - ../../../integrations/observability/database/
---

По умолчанию журналы доступа записываются в stdout. Для сохранения запросов LLM настройте запись в таблицу `request_logs`. Журналирование в базу охватывает трафик LLM, а не все записи HTTP или MCP. Agentgateway может использовать базу конфигурации или отдельную базу журналов запросов.

## Настройка базы данных {#set-up-the-database}

Agentgateway поддерживает хранение журналов в **SQLite** и **PostgreSQL**. Задайте URL подключения в `config.logging.database.url`. Тип базы определяется по URL: `postgres://` и `postgresql://` используют PostgreSQL, остальные значения трактуются как путь к SQLite. В веб-интерфейсе нет поля `config.logging.database`, поэтому задайте его в файле конфигурации.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  logging:
    database:
      url: "sqlite:///data/logs.db"                        # SQLite
      # url: "postgres://user:password@host:5432/dbname"  # PostgreSQL
```

Если база данных для [хранения конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}) задана в `config.database`, agentgateway автоматически использует её для журналов доступа. Дополнительная настройка не нужна, если вы не хотите использовать отдельную базу для журналов или отключить запись журналов в базу.

Настройку базы, включая развёртывание PostgreSQL в Kubernetes, см. в разделе [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).

> [!IMPORTANT]
> Чарт Helm создаёт `config.database` и `config.storage` из значений `mode` и `database.postgres.url`. Не задавайте эти два раздела в `values.yaml`. Для отдельной базы журналов при установке Helm задайте `config.logging.database` внутри поля верхнего уровня `config` чарта.
>
> ```yaml
> mode: database
> database:
>   postgres:
>     url: "postgres://user:password@host:5432/agentgateway"
> config:
>   logging:
>     database:
>       url: "postgres://user:password@host:5432/agentgateway_logs"
> ```

> [!NOTE]
> [Настройки журналов доступа]({{< link-hextra path="/documentation/observability/access-logs/view/#add-custom-fields-to-logs" >}}) взаимодействуют с базой следующим образом:
> - **`filter`**: Фильтрация через `frontendPolicies.accessLog.filter` действует на stdout и базу. Запрос, исключённый из stdout, также не попадает в базу.
> - **`add`**: Атрибуты `frontendPolicies.accessLog.add` добавляются только в stdout. Для дополнительных полей записей базы используйте `frontendPolicies.accessLog.database.add`.
> - **`remove`**: Атрибуты из `frontendPolicies.accessLog.remove` удаляются только из stdout. Схема базы фиксирована, поэтому эта настройка не влияет на сохраняемые данные.

## Сохраняемые данные журналов доступа {#access-log-data-storage}

Каждая запись содержит следующие данные.

| Категория | Содержимое |
|----------|-----------------|
| **Время** | Метки начала и конца запроса, длительность в миллисекундах |
| **HTTP** | Код состояния ответа и сообщение об ошибке при наличии |
| **Генеративный ИИ** | Имя операции, провайдер (например, `openai`), модель запроса и ответа, число входных, выходных и всех токенов, фактическая стоимость в USD при настроенном каталоге стоимости моделей |
| **Подробности токенов** | Входные токены чтения и записи кэша промптов и токены рассуждения. Подробнее см. [Столбцы токенов и задержек](#token-latency-columns). |
| **Задержка** | Время до первого токена и время на выходной токен потоковых ответов |
| **Идентификация** | Пользователь и группа из метаданных API-ключа или утверждения JWT, user agent клиента |
| **Контекст трассировки** | Идентификаторы трассировки и спана OpenTelemetry при включённой трассировке |
| **Атрибуты** | Все пользовательские атрибуты журнала в виде JSON |

### Столбцы токенов и задержек {#token-latency-columns}

`request_logs` содержит следующие столбцы токенов и задержек. Значения токенов пусты, если они не сообщены. Значения задержек пусты для непотоковых ответов.

| Столбец | Описание | Атрибут журнала |
|--------|-------------|---------------|
| `cache_read_input_tokens` | Входные токены, прочитанные провайдером из кэша промптов. | `gen_ai.usage.cache_read.input_tokens` |
| `cache_creation_input_tokens` | Входные токены, записанные провайдером в кэш промптов. | `gen_ai.usage.cache_creation.input_tokens` |
| `reasoning_tokens` | Выходные токены, использованные моделью для рассуждения. | `gen_ai.usage.reasoning_tokens` |
| `time_to_first_token_ms` | Время генерации первого токена ответа в миллисекундах. | `agw.ai.time_to_first_token` |
| `time_per_output_token_ms` | Среднее время генерации выходного токена в миллисекундах. | `agw.ai.time_per_output_token` |

`agctl standalone analytics` использует эти столбцы для доли попаданий в кэш, среднего времени до первого токена и числа выходных токенов в секунду.

Если проверка промпта отклоняет запрос LLM до вызова провайдера, запись всё равно сохраняется в базе. Страница **Logs** показывает отказ. Запись содержит метаданные запроса LLM, но не поля ответа провайдера, поскольку запрос до него не дошёл.

По умолчанию содержимое промптов и ответов LLM не сохраняется. Для записи задайте `llm: full` в `frontendPolicies.accessLog.database` через веб-интерфейс или файл конфигурации.

{{< tabs >}}
{{% tab name="UI" %}}
Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).

1. Откройте **Settings** > **Observability**, например [http://localhost:15000/ui/settings/observability](http://localhost:15000/ui/settings/observability), и нажмите карточку **Access logs**.
2. В разделе **Database** выберите **Full** в списке **LLM detail**.

   {{< reuse-image src="img/ui-access-logs-database-llm.png" srcDark="img/ui-access-logs-database-llm-dark.png" alt="Панель журналов доступа с разделом Database и значением Full в LLM detail" >}}

3. Нажмите **Save policy**.

Также можно открыть **Logs**, например [http://localhost:15000/ui/llm/logs](http://localhost:15000/ui/llm/logs), нажать **Settings**, выбрать **Include prompts and completions in logs** и нажать **Save settings**. Снятие флажка задаёт `llm: metadata`, а не удаляет поле.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    database:
      llm: full
```
{{% /tab %}}
{{< /tabs >}}

Столбцы PostgreSQL типов text и JSONB не могут хранить символ U+0000 (NUL). Перед записью agentgateway заменяет его на U+FFFD в любом текстовом значении или ключе JSON. Остальная часть записи сохраняется как обычно.

## Миграции схемы {#schema-migrations}

При запуске agentgateway выполняет миграции базы журналов запросов, заданной в `config.logging.database`, или базы из `config.database`, если `config.logging.database` не задано. Если задано `config.logging.database.enabled: false`, agentgateway не запускает хранилище журналов и не выполняет миграции его базы.

Применённые изменения записываются в `_agentgateway_request_log_migrations` и выполняются только один раз.

В PostgreSQL миграции журнала запросов задают `statement_timeout` сеанса равным `0`. Тайм-аут роли базы данных не прерывает длительную миграцию. При ожидании блокировки схемы сеанс миграции по-прежнему использует `10s` для `lock_timeout`.

Обновление с предыдущей версии, например 1.6, добавляет [столбцы токенов и задержек](#token-latency-columns). Старые записи LLM заполняются из `attributes_json`, поэтому аналитика включает запросы до обновления.

На больших таблицах заполнение может замедлить первый запуск. Перед обновлением создайте резервную копию базы журналов.

Для проверки применённых изменений SQLite запросите таблицу миграций.

```sh
sqlite3 /path/to/logs.db \
  "SELECT version, description, success FROM _agentgateway_request_log_migrations;"
```

Пример вывода:

```
1|create request log schema|1
2|add request log analytics columns|1
```

В PostgreSQL таблица также содержит версию `3`, `backfill request log analytics columns`.

### Возврат к предыдущей версии {#downgrade}

После миграции поведение при возврате зависит от базы.

* **SQLite**: Старые версии продолжают записывать журналы, оставляя новые столбцы пустыми. Повторное обновление не запускает миграцию заново, поэтому эти записи остаются незаполненными.
* **PostgreSQL**: Старые версии не запускаются, поскольку не распознают миграции. Для возврата выполните шаги этого раздела.

  ```
  Error: failed to migrate request log database schema
      migration 2 was previously applied but is missing in the resolved migrations
  ```

Для возврата agentgateway с базой журналов PostgreSQL:

1. Удалите новые записи миграций. Новые столбцы остаются, а старая версия их игнорирует. В следующей команде `DATABASE_URL` содержит URL подключения к базе журналов.

   ```sh
   psql "$DATABASE_URL" \
     -c "DELETE FROM _agentgateway_request_log_migrations WHERE version IN (2, 3);"
   ```

   Пример вывода:

   ```
   DELETE 2
   ```

2. Запустите предыдущую версию agentgateway.

3. Необязательно: для последующего возврата на новую версию снова обновите agentgateway. Миграции повторятся и заполнят новые столбцы, включая журналы, записанные после отката.

## Запросы к базе данных {#query-the-database}

Используйте [agctl]({{< link-hextra path="/documentation/operations/agctl/" >}}) для обычных запросов через API шлюза. На машине с CLI не нужны учётные данные базы.

```sh
agctl standalone logs --limit 10
agctl standalone logs --since 1h --attributes -o json
agctl standalone analytics --by provider,model --since 24h
```

Для просмотра сохранённых промпта и ответа выполните `agctl standalone logs <request-id>` с идентификатором из списка. Содержимое доступно только при включённой записи. Фильтры и потоковый просмотр см. [Просмотр журналов запросов LLM через agctl]({{< link-hextra path="/documentation/observability/access-logs/view/#cli" >}}).

### Запросы через клиент базы данных {#query-with-a-database-client}

Используйте клиент базы для прямого просмотра `request_logs` и проверки записи журналов. Следующие примеры показывают 10 последних записей.

{{< tabs >}}
{{% tab name="SQLite" %}}

```sh
sqlite3 /path/to/logs.db \
  "SELECT id, started_at, http_status, gen_ai_provider_name, duration_ms FROM request_logs ORDER BY started_at DESC LIMIT 10;"
```

{{% /tab %}}
{{% tab name="PostgreSQL" %}}

```sh
psql "postgres://user:password@host:5432/dbname" \
  -c "SELECT id, started_at, http_status, gen_ai_provider_name, duration_ms FROM request_logs ORDER BY started_at DESC LIMIT 10;"
```

{{% /tab %}}
{{< /tabs >}}

Для включения промптов и ответов LLM при `llm: full` присоедините таблицу `request_log_payloads`.

```sql
SELECT r.id, r.started_at, r.http_status, p.request_prompt_json, p.response_completion_json
FROM request_logs r
LEFT JOIN request_log_payloads p ON r.id = p.log_id
ORDER BY r.started_at DESC
LIMIT 10;
```

## Добавление полей в журналы базы данных {#add-custom-fields-to-database-logs}

Используйте `frontendPolicies.accessLog.database.add` для сохранения дополнительных полей журнала, вычисляемых как выражения CEL для каждой записи.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Settings** > **Observability** и нажмите карточку **Access logs**.
2. В разделе **Database**, в **Database fields**, введите имя `user_id` и значение `request.headers["x-user-id"]`, затем нажмите **Add**.

   {{< reuse-image src="img/ui-access-logs-database-fields.png" srcDark="img/ui-access-logs-database-fields-dark.png" alt="Панель журналов доступа с разделом Database и полем user_id из заголовка запроса x-user-id" >}}

3. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    database:
      add:
        user_id: 'request.headers["x-user-id"]'
```
{{% /tab %}}
{{< /tabs >}}

Пользовательские поля сохраняются JSON-объектом в `attributes_json` таблицы `request_logs`, а не отдельными столбцами. После ещё одного запроса LLM проверьте новые поля через CLI или JSON-функциями базы ниже.

```sh
agctl standalone logs --attributes -o json
agctl standalone analytics --by user_id --since 1h
```

{{< tabs >}}
{{% tab name="SQLite" %}}

```sh
sqlite3 /path/to/logs.db \
  "SELECT id, json_extract(attributes_json, '$.user_id') AS user_id, started_at, http_status
FROM request_logs
ORDER BY started_at DESC
LIMIT 10;"
```

{{% /tab %}}
{{% tab name="PostgreSQL" %}}

```sh
psql "postgres://user:password@host:5432/dbname" \
  -c "SELECT id, attributes_json->>'user_id' AS user_id, started_at, http_status FROM request_logs ORDER BY started_at DESC LIMIT 10;"
```

{{% /tab %}}
{{< /tabs >}}

## Отключение журналирования в базу {#disable-database-logging}

Чтобы прекратить запись журналов запросов в базу, задайте `config.logging.database.enabled` равным `false` и перезапустите agentgateway. Хранилище журналов не запускается, даже если `config.database` настроено для других функций, например бюджетов или гибридного хранения конфигурации.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
config:
  logging:
    database:
      enabled: false
```

Журналы доступа продолжают выводиться в stdout. Страницы веб-интерфейса с данными из базы и команды `agctl standalone logs` и `agctl standalone analytics` становятся недоступны.

Поле `enabled` работает следующим образом.

| Значение | Поведение |
| -- | -- |
| Не задано | Agentgateway сохраняет журналы запросов, если задано `config.logging.database.url` или `config.database.url`. |
| `true` | Agentgateway сохраняет журналы запросов. Требуется `config.logging.database.url` или `config.database.url`. |
| `false` | Agentgateway не сохраняет журналы запросов. Остальные настройки `config.logging.database` игнорируются. |
