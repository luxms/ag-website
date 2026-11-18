---
title: Jaeger
weight: 20
description: "Экспортируйте трассировки agentgateway в Jaeger для локального сбора и просмотра через встроенный приёмник OTLP и веб-интерфейс."
aliases:
  - ../../../../integrations/observability/jaeger/
---

[Jaeger](https://www.jaegertracing.io/) — открытая платформа распределённой трассировки для сбора, хранения и визуализации трассировок. Она позволяет быстро настроить трассировку agentgateway: встроенный приёмник OTLP избавляет от отдельного коллектора, а веб-интерфейс позволяет просматривать спаны и выполнять запросы к ним.

Jaeger лучше всего подходит для локальной разработки и тестирования. Для промышленной среды рассмотрите передачу трассировок через [OpenTelemetry Collector]({{< link-hextra path="/documentation/observability/traces/configs/otel/" >}}), чтобы отправлять их в несколько бэкендов или применять конвейеры обработки перед экспортом.

Способ настройки Jaeger зависит от способа установки agentgateway.

## Установка из исполняемого файла и Docker {#binary-docker}

Запустите контейнер Jaeger на том же хосте, что и agentgateway.

1. Запустите контейнер Jaeger на хосте agentgateway.
   ```sh
   docker run -d --name jaeger \
     -p 16686:16686 \
     -p 4317:4317 \
     -e COLLECTOR_OTLP_ENABLED=true \
     jaegertracing/all-in-one:latest
   ```

2. Укажите конечную точку Jaeger в agentgateway. Это можно сделать через веб-интерфейс или файл конфигурации.

   {{< tabs >}}
   {{% tab name="UI" %}}
   Возможность сохранения в веб-интерфейсе зависит от режима хранения. Подробнее см. в разделе [Сохранение изменений из веб-интерфейса]({{< link-hextra path="/documentation/setup/ui/launch-ui/#save-changes" >}}).

   1. Откройте страницу **Settings** > **Observability**, например [http://localhost:15000/ui/settings/observability](http://localhost:15000/ui/settings/observability), и нажмите карточку **Tracing**.
   2. Оставьте `localhost:4317` в **Host** и **gRPC** в **Protocol**.
   3. Введите `true` в **Random sampling**.

      {{< reuse-image src="img/ui-tracing-enable.png" srcDark="img/ui-tracing-enable-dark.png" alt="Панель трассировки с протоколом gRPC в разделе Export и значением true для случайной выборки в разделе Sampling" >}}

   4. Нажмите **Save policy**.
   {{% /tab %}}
   {{% tab name="Config file" %}}
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     tracing:
       host: localhost:4317
       randomSampling: true
   ```
   {{% /tab %}}
   {{< /tabs >}}

   > [!NOTE]
   > {{< reuse "agw-docs/standalone/observability/docker-collector-host.md" >}}

3. Откройте веб-интерфейс Jaeger по адресу [http://localhost:16686](http://localhost:16686) для просмотра трассировок.

4. По завершении удалите контейнер Jaeger.
   ```sh
   docker rm -f jaeger
   ```

## Установка с Helm {#helm}

Установите Jaeger в кластер с помощью Helm и укажите в agentgateway сервис коллектора Jaeger.

1. Установите чарт Helm Jaeger.
   ```sh
   helm repo add jaegertracing https://jaegertracing.github.io/helm-charts
   helm install jaeger jaegertracing/jaeger -n monitoring --create-namespace
   ```

2. Убедитесь, что поды запущены и работают.
   ```sh
   kubectl get pods -n monitoring
   ```

3. Обновите `values.yaml` agentgateway, указав сервис коллектора Jaeger. Чарт принимает конфигурацию agentgateway в поле верхнего уровня `config`.
   ```yaml
   config:
     frontendPolicies:
       tracing:
         host: jaeger.monitoring.svc.cluster.local:4317
         randomSampling: true
   ```

4. Примените изменение с помощью обновления Helm.
   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

5. По завершении удалите Jaeger и пространство имён мониторинга.
   ```sh
   helm uninstall jaeger -n monitoring
   kubectl delete namespace monitoring
   ```

## Другие конфигурации {#other-configurations}

Ознакомьтесь с другими распространёнными примерами конфигурации.

### Docker Compose {#docker-compose}

Запустите agentgateway и Jaeger в одном стеке Docker Compose. Jaeger доступен из agentgateway по имени сервиса Docker `jaeger:4317`.

1. Создайте файл `docker-compose.yaml` со следующим содержимым.
   ```yaml
   services:
     agentgateway:
       image: cr.agentgateway.dev/agentgateway:latest
       ports:
         - "3000:3000"
       volumes:
         - ./config.yaml:/config.yaml:ro
       command: ["-f", "/config.yaml"]
       depends_on:
         - jaeger

     jaeger:
       image: jaegertracing/all-in-one:latest
       ports:
         - "16686:16686"
         - "4317:4317"
       environment:
         - COLLECTOR_OTLP_ENABLED=true
   ```

2. В файле конфигурации agentgateway укажите имя сервиса Jaeger как хост трассировки.
   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   frontendPolicies:
     tracing:
       host: jaeger:4317
       randomSampling: true
   ```

3. Запустите стек.
   ```sh
   docker compose up -d
   ```

4. Откройте веб-интерфейс Jaeger по адресу [http://localhost:16686](http://localhost:16686) для просмотра трассировок.

5. По завершении остановите и удалите стек.
   ```sh
   docker compose down
   ```