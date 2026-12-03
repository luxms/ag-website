---
title: Экспорт журналов по OTLP
weight: 20
description: "Экспортируйте журналы доступа agentgateway как объекты OTLP LogRecord в OpenTelemetry Collector или любой совместимый бэкенд."
---

Экспорт журналов дополняет вывод stdout: журналы можно отправлять коллектору, сохраняя локальный просмотр.

В этом руководстве вы настроите OpenTelemetry Collector для приёма журналов доступа agentgateway.

Способ настройки коллектора зависит от способа установки agentgateway.

## Установка из исполняемого файла и Docker {#binary-docker}

Запустите OTel Collector в контейнере Docker на хосте agentgateway.

1. Создайте `otel-collector-config.yaml` с приёмником OTLP и конвейером журналов.
   ```sh
   cat > otel-collector-config.yaml << 'EOF'
   receivers:
     otlp:
       protocols:
         grpc:
           endpoint: 0.0.0.0:4317
   processors:
     batch:
   exporters:
     debug:
       verbosity: detailed
   service:
     pipelines:
       logs:
         receivers: [otlp]
         processors: [batch]
         exporters: [debug]
   EOF
   ```
   Замените экспортёр `debug` экспортёром своего бэкенда журналов, например Loki, Elasticsearch или OTLP-совместимого хранилища.

2. Запустите контейнер OTel Collector и смонтируйте файл конфигурации.
   ```sh
   docker run -d --name otel-collector \
     -p 4317:4317 \
     -v $(pwd)/otel-collector-config.yaml:/etc/otelcol/config.yaml \
     otel/opentelemetry-collector:latest
   ```

3. Настройте отправку журналов доступа agentgateway коллектору через веб-интерфейс или файл конфигурации.

   {{< tabs >}}
   {{% tab name="UI" %}}
   Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).

   1. Откройте **Settings** > **Observability**, например [http://localhost:15000/ui/settings/observability](http://localhost:15000/ui/settings/observability), и нажмите карточку **Access logs**.
   2. В разделе **OTLP export** выберите **Export logs over OTLP**.
   3. Оставьте `localhost:4317` в **Collector host** и **gRPC** в **Protocol**.

      {{< reuse-image src="img/ui-access-logs-otlp.png" srcDark="img/ui-access-logs-otlp-dark.png" alt="Панель журналов доступа с включённым Export logs over OTLP, хостом коллектора localhost:4317 и протоколом gRPC" >}}

   4. Нажмите **Save policy**. Веб-интерфейс сохраняет раздел `frontendPolicies.accessLog.otlp` конфигурации.
   {{% /tab %}}
   {{% tab name="Файл конфигурации" %}}
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     accessLog:
       otlp:
         host: localhost:4317
   ```
   {{% /tab %}}
   {{< /tabs >}}

   > [!NOTE]
   > {{< reuse "agw-docs/standalone/observability/docker-collector-host.md" >}}

4. Отправьте запрос через agentgateway и убедитесь по выводу коллектора, что записи журналов поступают.
   ```sh
   docker logs otel-collector
   ```
   Каждый проксированный запрос отображается в выводе коллектора как запись `LogRecord` с отметкой времени и телом. Отметка указывает время формирования записи. В теле указаны метод запроса, путь и код ответа. Найдите блок, начинающийся с `LogRecord #`. Он содержит атрибуты, например `gateway`, `http.request.method`, `url.path` и `http.response.status_code`. Для атрибутов HTTP используются имена из семантических соглашений OpenTelemetry. Записи относятся к области инструментирования `agentgateway.access`, которую коллектор выводит в строке `InstrumentationScope` блока `ScopeLogs`.

5. По завершении удалите контейнер OTel Collector.
   ```sh
   docker rm -f otel-collector
   ```

## Установка с Helm {#helm}

Разверните OTel Collector в кластере через чарт Helm OpenTelemetry и укажите его сервис в agentgateway.

1. Добавьте репозиторий Helm OpenTelemetry.
   ```sh
   helm repo add open-telemetry https://open-telemetry.github.io/opentelemetry-helm-charts
   helm repo update
   ```

2. Создайте `values.yaml` с определением конвейера коллектора.
   ```yaml
   mode: deployment
   config:
     receivers:
       otlp:
         protocols:
           grpc:
             endpoint: 0.0.0.0:4317
     processors:
       batch:
     exporters:
       debug:
         verbosity: detailed
     service:
       pipelines:
         logs:
           receivers: [otlp]
           processors: [batch]
           exporters: [debug]
   ```
   Замените экспортёр `debug` экспортёром своего бэкенда журналов.

3. Установите чарт OTel Collector.
   ```sh
   helm install otel-collector open-telemetry/opentelemetry-collector \
     -n monitoring --create-namespace \
     -f values.yaml
   ```

4. Убедитесь, что под коллектора работает.
   ```sh
   kubectl get pods -n monitoring
   ```

5. Обновите `values.yaml` agentgateway для отправки журналов доступа сервису коллектора. Чарт принимает конфигурацию agentgateway в поле верхнего уровня `config`.
   ```yaml
   config:
     frontendPolicies:
       accessLog:
         otlp:
           host: otel-collector.monitoring.svc.cluster.local:4317
   ```

6. Примените изменение обновлением Helm.
   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

7. Отправьте запрос через agentgateway и убедитесь по журналам коллектора, что записи поступают.
   ```sh
   kubectl logs -n monitoring deployment/otel-collector
   ```
   Каждый проксированный запрос отображается как запись `LogRecord` с отметкой времени и телом. Отметка указывает время формирования записи, а тело содержит метод запроса, путь и код ответа. Найдите блок, начинающийся с `LogRecord #`. Он содержит атрибуты, например `gateway`, `http.request.method`, `url.path` и `http.response.status_code`. Записи относятся к области инструментирования `agentgateway.access`, которую коллектор выводит в строке `InstrumentationScope` блока `ScopeLogs`.

8. По завершении удалите OTel Collector и пространство имён мониторинга.
   ```sh
   helm uninstall otel-collector -n monitoring
   kubectl delete namespace monitoring
   ```

## Другие конфигурации {#other-configurations}

Ознакомьтесь с другими распространёнными настройками экспорта журналов доступа в OTLP-совместимый бэкенд.

### Фильтрация журналов перед экспортом {#filter-logs-before-export}

Фильтруйте экспортируемые журналы полем `accessLog.otlp.filter`. Без `otlp.filter` экспорт OTLP использует общий `filter` (`frontendPolicies.accessLog.filter`). Если `otlp.filter` задан, он переопределяет общий фильтр только для OTLP. Поэтому в бэкенд OTLP можно отправлять другой набор журналов, чем в stdout и базу данных.

Следующий пример отправляет коллектору OTLP только ошибки, записывая все запросы в stdout.

{{< tabs >}}
{{% tab name="UI" %}}
1. Откройте **Settings** > **Observability** и нажмите карточку **Access logs**.
2. В **OTLP export** выберите **Export logs over OTLP** и оставьте `localhost:4317` в **Collector host**.
3. Введите `response.code >= 400` в **OTLP filter**. Для общего фильтра используйте **Filter** в разделе **Log fields**.

   {{< reuse-image src="img/ui-access-logs-otlp-filter.png" srcDark="img/ui-access-logs-otlp-filter-dark.png" alt="Панель журналов доступа с экспортом OTLP, хостом localhost:4317, протоколом gRPC и фильтром response.code >= 400" >}}

4. Нажмите **Save policy**.
{{% /tab %}}
{{% tab name="Файл конфигурации" %}}
```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    otlp:
      host: localhost:4317
      filter: 'response.code >= 400'
```
{{% /tab %}}
{{< /tabs >}}

Следующий пример записывает только ошибки в stdout, базу данных и коллектор OTLP. Поскольку `otlp.filter` не задан, общий фильтр действует на все три назначения.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    filter: 'response.code >= 400'
    otlp:
      host: localhost:4317
```

Следующий пример записывает только ошибки в stdout и базу данных, но отправляет все запросы коллектору OTLP. Для переопределения общего фильтра задайте `otlp.filter` явно.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    filter: 'response.code >= 400'
    otlp:
      host: localhost:4317
      filter: 'true'
```

### Настройка экспортируемых полей {#customize-exported-fields}

Добавляйте или удаляйте поля записи журнала, экспортируемой в OTLP. Следующий пример добавляет `trace_id` из заголовка запроса `x-trace-id` и удаляет `server.address`.

Список `remove` сопоставляет имена атрибутов записи OTLP по семантическим соглашениям OpenTelemetry: `server.address`, `url.path`, `http.response.status_code`. Журнал stdout сохраняет `http.host`, `http.path` и `http.status`; настройка OTLP `fields` его не меняет. Имя, отсутствующее в записи OTLP, например `http.host`, ничего не удаляет.

В веб-интерфейсе нет поля `otlp.fields`, поэтому задайте его в файле конфигурации.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  accessLog:
    otlp:
      host: localhost:4317
      fields:
        add:
          trace_id: 'request.headers["x-trace-id"]'
        remove:
          - server.address
```

