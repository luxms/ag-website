---
title: OpenTelemetry Collector (OTel)
weight: 10
description: "Направляйте трассировки agentgateway через OpenTelemetry Collector для отправки в несколько бэкендов или применения конвейеров обработки."
aliases:
  - ../../../../integrations/observability/opentelemetry/
---

[OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) — независимый от поставщика прокси для приёма, обработки и экспорта телеметрии. В промышленной среде коллектор позволяет направлять трассировки agentgateway в несколько бэкендов, применять конвейеры обработки, например пакетирование или фильтрацию, и менять бэкенды без изменения конфигурации agentgateway.

Способ настройки OTel Collector зависит от способа установки agentgateway.

{{< tabs >}}
{{% tab name="Исполняемый файл и Docker" %}}

Запустите OTel Collector в контейнере Docker на том же хосте, что и agentgateway, и укажите для agentgateway адрес `localhost:4317`.

1. Создайте файл `otel-collector-config.yaml`, определяющий приёмник OTLP, процессор пакетной обработки и выбранный экспортёр.
   ```yaml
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
       traces:
         receivers: [otlp]
         processors: [batch]
         exporters: [debug]
   ```
   Замените экспортёр `debug` экспортёром вашего бэкенда трассировок. Полный пример экспорта в Jaeger см. в файле [otel-collector-config.yaml](https://raw.githubusercontent.com/agentgateway/agentgateway/v1.7.0/examples/mcp-telemetry/otel-collector-config.yaml).

2. Запустите контейнер OTel Collector и смонтируйте файл конфигурации.
   ```sh
   docker run -d --name otel-collector \
     -p 4317:4317 \
     -v $(pwd)/otel-collector-config.yaml:/etc/otelcol/config.yaml \
     otel/opentelemetry-collector:latest
   ```

3. Настройте отправку трассировок agentgateway в коллектор.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     tracing:
       host: localhost:4317
       randomSampling: true
   ```

   > [!NOTE]
   > {{< reuse "agw-docs/standalone/observability/docker-collector-host.md" >}}

4. По завершении удалите контейнер OTel Collector.
   ```sh
   docker rm -f otel-collector
   ```

{{% /tab %}}
{{% tab name="Kubernetes (Helm)" %}}

Разверните OTel Collector в кластере с помощью чарта Helm OpenTelemetry и укажите его сервис в agentgateway.

1. Добавьте репозиторий Helm OpenTelemetry.
   ```sh
   helm repo add open-telemetry https://open-telemetry.github.io/opentelemetry-helm-charts
   helm repo update
   ```

2. Создайте файл `values.yaml` с определением конвейера коллектора.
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
         traces:
           receivers: [otlp]
           processors: [batch]
           exporters: [debug]
   ```
   Замените экспортёр `debug` экспортёром вашего бэкенда трассировок. Полный пример экспорта в Jaeger см. в файле [otel-collector-config.yaml](https://raw.githubusercontent.com/agentgateway/agentgateway/v1.7.0/examples/mcp-telemetry/otel-collector-config.yaml).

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

5. Обновите `values.yaml` agentgateway для отправки трассировок сервису коллектора. Чарт принимает конфигурацию agentgateway в поле верхнего уровня `config`.
   ```yaml
   config:
     frontendPolicies:
       tracing:
         host: otel-collector.monitoring.svc.cluster.local:4317
         randomSampling: true
   ```

6. Примените изменение с помощью обновления Helm.
   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

7. По завершении удалите OTel Collector и пространство имён мониторинга.
   ```sh
   helm uninstall otel-collector -n monitoring
   kubectl delete namespace monitoring
   ```

{{% /tab %}}
{{< /tabs >}}
