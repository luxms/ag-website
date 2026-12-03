---
title: Arize Phoenix
weight: 30
description: Интеграция agentgateway с Arize Phoenix для трассировки и оценки LLM
---

[Arize Phoenix](https://arize.com/phoenix/) — платформа наблюдаемости LLM с открытым исходным кодом для трассировки, оценки и отладки.

## Возможности {#features}

- **Трассировка LLM** — трассировка всех вызовов LLM с полным контекстом
- **Оценка** — встроенные средства оценки LLM для проверки качества
- **Анализ эмбеддингов** — визуализация и отладка эмбеддингов
- **Управление наборами данных** — создание и управление наборами данных для оценки
- **Открытый исходный код** — собственное размещение или облако Arize

## Быстрый старт {#quick-start}

Phoenix 21.0 и новее включают аутентификацию по умолчанию и отклоняют трассировки без ключа API. В следующем локальном быстром старте аутентификация отключается переменной среды `PHOENIX_ENABLE_AUTH=false`, чтобы вы могли попробовать интеграцию без ключа API. Для общего или рабочего экземпляра Phoenix оставляйте аутентификацию включённой и [отправляйте ключ API с трассировками](#authentication).

Запустите Phoenix локально:

```bash
pip install arize-phoenix
PHOENIX_ENABLE_AUTH=false phoenix serve
```

Или с помощью Docker. Опубликуйте также порт 4317, поскольку agentgateway отправляет трассировки на порт gRPC Phoenix.

```bash
docker run -e PHOENIX_ENABLE_AUTH=false -p 6006:6006 -p 4317:4317 arizephoenix/phoenix:latest
```

Откройте Phoenix по адресу [http://localhost:6006](http://localhost:6006).

## Конфигурация {#configuration}

Phoenix напрямую принимает трассировки OpenTelemetry на порту 4317 (gRPC) и порту 6006 (HTTP), поэтому agentgateway может экспортировать их непосредственно в Phoenix без промежуточного OpenTelemetry Collector.

Настройте agentgateway для отправки трассировок непосредственно в Phoenix.

Трассировку можно настроить в веб-интерфейсе или файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).

1. Создайте конфигурацию для маршрутизации трафика LLM и запустите agentgateway.
   ```yaml
   cat <<'EOF' > config.yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
   routes:
   - backends:
     - ai:
         name: openai
         provider:
           openAI:
             model: gpt-4o-mini
     policies:
       backendAuth:
         key: "$OPENAI_API_KEY"
   EOF
   ```
   ```sh
   agentgateway -f config.yaml
   ```
2. Откройте страницу **Settings** > **Observability**, например [http://localhost:15000/ui/settings/observability](http://localhost:15000/ui/settings/observability), и нажмите карточку **Tracing**.
3. На панели **Tracing** настройте следующие поля.
   1. **Host**: Оставьте `localhost:4317`.
   2. **Protocol**: Оставьте **gRPC**. Веб-интерфейс не записывает стандартное значение `protocol: grpc` в конфигурацию.
   3. **Random sampling**: Введите `true`.

   {{< reuse-image src="img/ui-tracing-enable.png" srcDark="img/ui-tracing-enable-dark.png" alt="Панель Tracing в разделе экспорта и выборки с протоколом gRPC, включённой случайной выборкой и стандартным хостом localhost:4317" >}}

4. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: localhost:4317
    protocol: grpc
    randomSampling: true
gateways:
  default:
    port: 3000
routes:
- backends:
  - ai:
      name: openai
      provider:
        openAI:
          model: gpt-4o-mini
  policies:
    backendAuth:
      key: "$OPENAI_API_KEY"
```
{{% /tab %}}
{{< /tabs >}}

## Отправка трассировок с ключом API {#authentication}

Если в вашем Phoenix включена аутентификация, agentgateway должен отправлять ключ API Phoenix при каждом экспорте трассировок. Иначе Phoenix отклоняет их.

1. Запустите Phoenix. Аутентификация включена по умолчанию. Если экземпляр из быстрого старта ещё работает, сначала остановите его, поскольку оба экземпляра используют порты 6006 и 4317. Версиям Phoenix до 21.0 также нужны переменные среды `PHOENIX_ENABLE_AUTH=true` и `PHOENIX_SECRET`.
   ```bash
   docker run -p 6006:6006 -p 4317:4317 arizephoenix/phoenix:latest
   ```
2. Откройте Phoenix по адресу [http://localhost:6006](http://localhost:6006) и войдите как стандартный администратор `admin@localhost` с паролем `admin`. При первом входе Phoenix попросит изменить пароль.
3. Перейдите в **Settings** > **API Keys** и создайте ключ в разделе **System API Keys**. Системный ключ принадлежит Phoenix, а не учётной записи пользователя, поэтому продолжит работать, если создавший его пользователь уйдёт.
4. Сохраните ключ в переменной среды.
   ```bash
   export PHOENIX_API_KEY=<your-api-key>
   ```
5. Добавьте ключ в политику трассировки через `backendAuth`. Agentgateway отправляет ключ в заголовке `Authorization: Bearer <key>`, который и проверяет Phoenix.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     tracing:
       host: localhost:4317
       protocol: grpc
       randomSampling: true
       policies:
         backendAuth:
           key: "$PHOENIX_API_KEY"
   gateways:
     default:
       port: 3000
   routes:
   - backends:
     - ai:
         name: openai
         provider:
           openAI:
             model: gpt-4o-mini
     policies:
       backendAuth:
         key: "$OPENAI_API_KEY"
   ```
6. Запустите agentgateway с обновлённой конфигурацией и отправьте через него запрос. Трассировка появится в проекте `default` в Phoenix. Если ключ отсутствует или неверен, Phoenix отклоняет экспорт, а в журналах agentgateway появляется ошибка `BatchSpanProcessor.ExportError`.

## Пример Docker Compose {#docker-compose-example}

Agentgateway экспортирует трассировки непосредственно в Phoenix, без OTel Collector:

```yaml
version: '3'
services:
  agentgateway:
    image: {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/standalone/image-tag-default.md" >}}
    ports:
      - "3000:3000"
    volumes:
      - ./config.yaml:/config.yaml:ro
    command: ["-f", "/config.yaml"]

  phoenix:
    image: arizephoenix/phoenix:latest
    environment:
      - PHOENIX_ENABLE_AUTH=false
    ports:
      - "6006:6006"
      - "4317:4317"
```

При использовании Docker Compose обновите config.yaml, указав имя сервиса Phoenix:

```yaml
frontendPolicies:
  tracing:
    host: phoenix:4317
    protocol: grpc
    randomSampling: true
```

## Дополнительные сведения {#learn-more}

- [Документация Phoenix](https://arize.com/docs/phoenix)
- [Интеграция с OpenTelemetry]({{< link-hextra path="/documentation/observability/traces/setup/" >}})
