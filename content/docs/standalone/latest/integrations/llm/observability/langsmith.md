---
title: LangSmith
weight: 20
description: Интеграция agentgateway с LangSmith для отладки и мониторинга LLM
---

[LangSmith](https://smith.langchain.com/) — платформа LangChain для отладки, тестирования, оценки и мониторинга приложений LLM.

## Возможности {#features}

- **Журналирование трассировок** — подробная запись запросов и ответов
- **Отладка** — пошаговая отладка вызовов LLM
- **Оценка** — автоматизированное тестирование и оценка
- **Мониторинг** — мониторинг рабочей среды и оповещения
- **Наборы данных** — создание и управление наборами данных для оценки

## Настройка {#setup}

1. Зарегистрируйтесь на [smith.langchain.com](https://smith.langchain.com/)
2. Создайте проект и получите ключ API

## Конфигурация {#configuration}

LangSmith принимает трассировки OpenTelemetry напрямую. Настройте agentgateway для экспорта трассировок непосредственно в LangSmith.

Трассировку можно настроить в веб-интерфейсе или файле конфигурации.

{{< tabs >}}
{{% tab name="Веб-интерфейс" %}}
Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).

1. Задайте ключ API, отправляемый политикой трассировки в заголовке `x-api-key`. Экспортируйте переменную в среде запуска agentgateway. Веб-интерфейс проверяет ссылки на переменные среды при сохранении, поэтому сохранение завершится сбоем, если у agentgateway нет этой переменной.
   ```bash
   export LANGSMITH_API_KEY="<your-langsmith-api-key>"
   ```
2. Создайте конфигурацию для маршрутизации трафика LLM и запустите agentgateway.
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
3. Откройте страницу **Settings** > **Observability**, например [http://localhost:15000/ui/settings/observability](http://localhost:15000/ui/settings/observability), и нажмите карточку **Tracing**.
4. На панели **Tracing** настройте следующие поля.
   1. **Host**: Введите `api.smith.langchain.com:443`.
   2. **Backend policies**: Введите следующий YAML для включения TLS и задания заголовка с ключом API.
      ```yaml
      backendTLS: {}
      requestHeaderModifier:
        set:
          x-api-key: "${LANGSMITH_API_KEY}"
      ```
   3. **Protocol**: Выберите **HTTP** и введите `/otel/v1/traces` в **Path**.
   4. **Random sampling**: Введите `true`.

   {{< reuse-image src="img/ui-tracing-langsmith.png" srcDark="img/ui-tracing-langsmith-dark.png" alt="Панель Tracing с хостом api.smith.langchain.com:443, политиками бэкенда backendTLS и заголовком x-api-key, протоколом HTTP и путём /otel/v1/traces" >}}

5. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: api.smith.langchain.com:443
    protocol: http
    path: /otel/v1/traces
    randomSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          x-api-key: "${LANGSMITH_API_KEY}"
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

Задайте ключ API, отправляемый политикой трассировки в заголовке `x-api-key`. Политика выбирает OTLP поверх HTTP, включает TLS бэкенда и использует полный путь приёма трассировок из [руководства LangSmith по OpenTelemetry](https://docs.langchain.com/langsmith/trace-with-opentelemetry).

```bash
export LANGSMITH_API_KEY="<your-langsmith-api-key>"
```

## Пример Docker Compose {#docker-compose-example}

Agentgateway экспортирует трассировки непосредственно в LangSmith, без OTel Collector:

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
      - LANGSMITH_API_KEY=${LANGSMITH_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
```

## Дополнительные сведения {#learn-more}

- [Документация LangSmith](https://docs.langchain.com/langsmith/observability)
- [Интеграция с OpenTelemetry]({{< link-hextra path="/documentation/observability/traces/setup/" >}})
