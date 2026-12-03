---
title: Langfuse
weight: 10
description: Интеграция agentgateway с Langfuse для аналитики LLM и управления промптами
---

[Langfuse](https://langfuse.com/) — платформа наблюдаемости LLM с открытым исходным кодом, предоставляющая управление промптами, аналитику и оценку.

## Возможности {#features}

- **Трассировка промптов** — журналирование всех промптов и ответов
- **Отслеживание стоимости** — мониторинг использования токенов и затрат
- **Анализ задержек** — отслеживание времени ответа
- **Управление промптами** — ведение версий и развёртывание промптов
- **Оценка** — выставление оценок и анализ результатов
- **Отслеживание пользователей** — отнесение использования к пользователям

## Настройка {#setup}

### Собственное размещение Langfuse {#self-hosted-langfuse}

Запустите Langfuse локально с помощью Docker:

```bash
git clone https://github.com/langfuse/langfuse.git
cd langfuse
docker compose up -d
```

Откройте Langfuse по адресу [http://localhost:3000](http://localhost:3000).

### Облачный Langfuse {#cloud-langfuse}

Зарегистрируйтесь на [langfuse.com](https://langfuse.com/) и получите ключи API.

## Конфигурация {#configuration}

Langfuse принимает трассировки OpenTelemetry напрямую. Настройте agentgateway для экспорта трассировок непосредственно в своё развёртывание Langfuse.

Задайте учётные данные, отправляемые политикой трассировки в заголовке `Authorization`. Экспортируйте переменную в среде запуска agentgateway. В режиме хранения `file` веб-интерфейс проверяет ссылки на переменные среды при сохранении, поэтому сохранение завершится сбоем, если у agentgateway нет этой переменной.

```bash
export LANGFUSE_AUTH_HEADER="$(printf '%s' '<your-public-key>:<your-secret-key>' | base64 | tr -d '\n')"
```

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
   1. **Host**: Введите `cloud.langfuse.com:443`. Для собственного экземпляра введите имя хоста Langfuse и порт.
   2. **Backend policies**: Введите следующий YAML для включения TLS и задания заголовка аутентификации.
      ```yaml
      backendTLS: {}
      requestHeaderModifier:
        set:
          Authorization: "Basic ${LANGFUSE_AUTH_HEADER}"
      ```
      В режиме хранения `hybrid` agentgateway сохраняет политики точно в том виде, в котором вы их вводите, и не подставляет значения переменных среды. Если ввести ссылку, agentgateway отправит в Langfuse буквальный текст `Basic ${LANGFUSE_AUTH_HEADER}`. Введите закодированные учётные данные вместо ссылки, например вывод `echo "$LANGFUSE_AUTH_HEADER"`, или настройте трассировку в файле конфигурации, как на вкладке **Файл конфигурации**.
   3. **Protocol**: Выберите **HTTP** и введите `/api/public/otel/v1/traces` в **Path**.
   4. **Random sampling**: Введите `true`.

   {{< reuse-image src="img/ui-tracing-langfuse.png" srcDark="img/ui-tracing-langfuse-dark.png" alt="Панель Tracing с хостом cloud.langfuse.com:443, политиками бэкенда backendTLS и заголовком Authorization, протоколом HTTP и путём трассировок Langfuse" >}}

4. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: cloud.langfuse.com:443
    protocol: http
    path: /api/public/otel/v1/traces
    randomSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          Authorization: "Basic ${LANGFUSE_AUTH_HEADER}"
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

### Аутентификация {#authentication}

Политика трассировки отправляет учётные данные `LANGFUSE_AUTH_HEADER` в заголовке `Authorization`. Она выбирает OTLP поверх HTTP, включает TLS бэкенда и использует полный путь приёма трассировок из [руководства Langfuse по OpenTelemetry](https://langfuse.com/integrations/native/opentelemetry).

Для собственного экземпляра замените `host` именем хоста Langfuse и портом, сохранив путь `/api/public/otel/v1/traces` и заголовок аутентификации. Удаляйте `backendTLS` только если назначение обслуживает обычный HTTP.

## Пример Docker Compose {#docker-compose-example}

Для **Langfuse Cloud** agentgateway экспортирует трассировки напрямую, без OTel Collector:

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
    environment:
      - LANGFUSE_AUTH_HEADER=${LANGFUSE_AUTH_HEADER}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
```

Для собственного размещения Langfuse используйте существующий экземпляр и убедитесь, что контейнер agentgateway может обращаться к его хосту.

## Дополнительные сведения {#learn-more}

- [Документация Langfuse](https://langfuse.com/docs)
- [Интеграция с OpenTelemetry]({{< link-hextra path="/documentation/observability/traces/setup/" >}})
