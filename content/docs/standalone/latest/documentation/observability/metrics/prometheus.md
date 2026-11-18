---
title: Prometheus
weight: 30
description: "Собирайте метрики agentgateway с помощью Prometheus."
aliases:
  - ../../../integrations/observability/prometheus/
---

[Prometheus](https://prometheus.io/) — открытая система мониторинга для сбора и хранения метрик временных рядов. Это стандартный способ сбора и запросов метрик agentgateway и источник данных [панели Grafana]({{< link-hextra path="/documentation/observability/metrics/grafana/" >}}). Prometheus подходит для agentgateway благодаря эффективной обработке меток с большим числом комбинаций: по маршрутам, моделям и провайдерам. Язык PromQL позволяет строить оповещения и панели по этим меткам.

Agentgateway готов к работе с Prometheus:

- Он предоставляет конечную точку `/metrics` на порту `15020` в формате [OpenMetrics](https://openmetrics.io/) для прямого сбора Prometheus.
- Все метрики используют префикс `agentgateway_` и согласованные метки идентификаторов маршрутов, позволяющие фильтровать и агрегировать по шлюзу, слушателю и маршруту без дополнительной настройки.
- В Kubernetes чарт agentgateway добавляет подам прокси аннотации `prometheus.io/scrape: "true"` и `prometheus.io/port: "15020"` для обнаружения по аннотациям, а также необязательный `PodMonitor` для Prometheus Operator.

## Настройка Prometheus {#set-up-prometheus}

Настройте экземпляр Prometheus и выполняйте запросы PromQL. Шаги настройки зависят от способа установки agentgateway.

{{< tabs >}}
{{% tab name="Исполняемый файл и Docker" %}}

1. Создайте конфигурацию Prometheus для сбора метрик agentgateway.

   ```yaml
   cat > prometheus.yml <<EOF
   scrape_configs:
     - job_name: agentgateway
       static_configs:
         - targets:
             - host.docker.internal:15020
       scrape_interval: 15s
   EOF
   ```

2. Запустите Prometheus через Docker. Флаг `--add-host` даёт контейнеру доступ к agentgateway на вашем компьютере по имени `host.docker.internal`, которое Docker Engine в Linux не предоставляет по умолчанию.

   ```sh
   docker run -d --name prometheus \
     -p 9090:9090 \
     --add-host=host.docker.internal:host-gateway \
     -v $(pwd)/prometheus.yml:/etc/prometheus/prometheus.yml \
     prom/prometheus:latest
   ```

3. Откройте веб-интерфейс Prometheus по адресу [http://localhost:9090](http://localhost:9090).

4. Выполните запрос PromQL для проверки сбора метрик agentgateway. Введите следующий запрос в веб-интерфейсе Prometheus и нажмите **Execute**.

   ```promql
   agentgateway_requests_total
   ```

   Результат показывает общее число запросов agentgateway с разбивкой по шлюзу, слушателю, маршруту и статусу.

   {{< reuse-image src="img/prometheus-query.png" srcDark="img/prometheus-query-dark.png"  >}}

5. По завершении удалите контейнер Prometheus.

   ```sh
   docker rm -f prometheus
   ```

{{% /tab %}}
{{% tab name="Kubernetes (Helm)" %}}

Для запуска Prometheus в Kubernetes рекомендуется чарт Helm `kube-prometheus-stack`, совместно устанавливающий Prometheus, Alertmanager и Grafana.

Установленный чартом Prometheus Operator обнаруживает цели сбора через `PodMonitor` и `ServiceMonitor`, а не аннотации подов `prometheus.io/scrape`. Включите `PodMonitor` чарта agentgateway и добавьте метку с именем релиза Prometheus, чтобы оператор выбрал его.

1. Добавьте репозиторий Helm сообщества Prometheus.

   ```sh
   helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
   helm repo update
   ```

2. Установите чарт `kube-prometheus-stack`.

   ```sh
   helm install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
     -n monitoring --create-namespace
   ```

3. Убедитесь, что поды работают.

   ```sh
   kubectl get pods -n monitoring
   ```

4. Включите `PodMonitor` agentgateway для сбора метрик прокси. Метка `release` должна совпадать с именем релиза `kube-prometheus-stack`.

   ```sh
   helm upgrade -i {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
     --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}} \
     --reuse-values \
     --set monitoring.enabled=true \
     --set monitoring.extraLabels.release=kube-prometheus-stack
   ```

5. Убедитесь, что `PodMonitor` создан.

   ```sh
   kubectl get podmonitor -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

6. Перенаправьте порт сервиса веб-интерфейса Prometheus.

   ```sh
   kubectl port-forward -n monitoring svc/kube-prometheus-stack-prometheus 9090:9090
   ```

7. Откройте веб-интерфейс Prometheus [http://localhost:9090](http://localhost:9090) для запросов метрик.

8. Выполните запрос PromQL для проверки сбора метрик agentgateway. Введите следующий запрос в веб-интерфейсе Prometheus и нажмите **Execute**.

   ```promql
   agentgateway_requests_total
   ```

   Результат показывает общее число запросов agentgateway с разбивкой по шлюзу, слушателю, маршруту и статусу.

   {{< reuse-image src="img/prometheus-query.png" srcDark="img/prometheus-query-dark.png"  >}}

9. По завершении удалите стек и пространство имён.

   ```sh
   helm uninstall kube-prometheus-stack -n monitoring
   kubectl delete namespace monitoring
   ```

{{% /tab %}}
{{< /tabs >}}

## Перемаркировка собранных метрик {#relabel-metrics}

Добавьте правила перемаркировки Prometheus Operator в PodMonitor автономного чарта Helm. Поддерживаются два типа:
* `relabelings` действуют на цель до сбора, например изменяют метки пода.
* `metricRelabelings` действуют на каждую собранную метрику перед сохранением, например удаляют метрику или метку.

Для полного прекращения публикации метрики прокси используйте [настройку `metrics.remove`]({{< link-hextra path="/documentation/observability/metrics/overview/#remove-metrics" >}}). Используйте `metricRelabelings`, если метрика должна оставаться на конечной точке, например для другого сборщика, но не нужна конкретному экземпляру Prometheus.

1. Сохраните правила перемаркировки в файл значений. Следующий пример удаляет гистограмму `agentgateway_upstream_call_duration_seconds` перед сохранением в Prometheus.

   ```yaml
   cat <<'EOF' > relabel-values.yaml
   monitoring:
     enabled: true
     podMonitor:
       metricRelabelings:
       - sourceLabels: [__name__]
         regex: agentgateway_upstream_call_duration_seconds.*
         action: drop
   EOF
   ```

   | Значение | Описание |
   | --- | --- |
   | `monitoring.podMonitor.relabelings` | Список правил перемаркировки Prometheus Operator для цели прокси до сбора метрик. |
   | `monitoring.podMonitor.metricRelabelings` | Список правил перемаркировки Prometheus Operator для собранных метрик прокси до сохранения. |

2. Обновите релиз Helm со значениями перемаркировки.

   ```sh
   helm upgrade {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
     --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}} \
     --reuse-values \
     -f relabel-values.yaml
   ```

3. После следующего сбора убедитесь в веб-интерфейсе Prometheus, что запрос не возвращает новых данных.

   ```promql
   agentgateway_upstream_call_duration_seconds_count
   ```

## Нативные и классические гистограммы {#histogram-types}

Метрики длительности и размера, например `agentgateway_request_duration_seconds` и `agentgateway_gen_ai_client_token_usage`, — гистограммы Prometheus со счётчиками наблюдений по интервалам. Поддерживаются два типа:
* **Классические гистограммы** используют фиксированные границы интервалов. Каждый интервал — отдельный временной ряд с суффиксом `_bucket` и меткой `le`, рядом с рядами `_sum` и `_count`. По умолчанию прокси публикует классические гистограммы.
* **[Нативные гистограммы](https://prometheus.io/docs/specs/native_histograms/)** автоматически выбирают экспоненциальные границы интервалов и хранят их в одном ряду. Они дают более точные процентили, обычно при меньшем объёме хранения. Предоставляются только в формате Prometheus protobuf.

Прокси может публиковать классические, нативные или оба типа гистограмм. Оба типа позволяют постепенно переводить панели и оповещения на нативные гистограммы. [Готовая панель Grafana]({{< link-hextra path="/documentation/observability/metrics/grafana/" >}}) вычисляет процентили по классическим рядам `_bucket`, поэтому сохраняйте их при использовании панели.

### Сбор нативных гистограмм {#native-histograms}

Для более точных процентилей в Prometheus включите публикацию нативных гистограмм прокси и их сбор PodMonitor автономного чарта Helm. Обе настройки по умолчанию отключены.

Перед началом убедитесь в наличии следующего:
* agentgateway установлен автономным чартом Helm, PodMonitor включён по инструкции [Настройка Prometheus](#set-up-prometheus).
* Prometheus v3.8.0 или новее.
* Prometheus Operator v0.88.0 или новее, добавляющий `scrapeNativeHistograms` в CRD PodMonitor.

1. Сохраните настройки гистограмм в файл значений.

   ```yaml
   cat <<'EOF' > histogram-values.yaml
   config:
     config:
       histograms: both
   monitoring:
     enabled: true
     podMonitor:
       scrapeNativeHistograms: true
       scrapeClassicHistograms: true
   EOF
   ```

   | Значение | Описание |
   | --- | --- |
   | `config.config.histograms` | Публикуемые гистограммы: `classic`, `native` или `both`. По умолчанию `classic`. Пример использует `both` для сохранения работы готовой панели Grafana. |
   | `monitoring.podMonitor.scrapeNativeHistograms` | Собирает нативные гистограммы. При `true` чарт добавляет `PrometheusProto` в протоколы сбора PodMonitor. По умолчанию `false`. |
   | `monitoring.podMonitor.scrapeClassicHistograms` | Собирает классические гистограммы. По умолчанию `true`. |

2. Обновите релиз Helm со значениями гистограмм. Прокси читает `config.histograms` только при запуске, поэтому обновление перезапускает поды.

   ```sh
   helm upgrade {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
     --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}} \
     --reuse-values \
     -f histogram-values.yaml
   ```

3. Убедитесь, что PodMonitor собирает нативные гистограммы. В выводе `scrapeNativeHistograms` равно `true`, а `scrapeProtocols` начинается с `PrometheusProto`.

   ```sh
   kubectl get podmonitor -n {{< reuse "agw-docs/snippets/namespace.md" >}} -o yaml
   ```

4. Отправьте несколько запросов через agentgateway. Затем выполните следующий запрос в веб-интерфейсе Prometheus. Имя метрики без `_bucket` возвращает результат только при хранении нативной гистограммы.

   ```promql
   histogram_quantile(0.95, sum(rate(agentgateway_request_duration_seconds[5m])))
   ```

## Другие конфигурации {#other-configurations}

Ознакомьтесь с другими распространёнными конфигурациями Prometheus.

### Docker Compose {#docker-compose}

Для совместного запуска agentgateway, Prometheus и Grafana одним стеком используйте Docker Compose вместо отдельных контейнеров.

```yaml
services:
  agentgateway:
    image: cr.agentgateway.dev/agentgateway:latest
    ports:
      - "3000:3000"
      - "15020:15020"
    volumes:
      - ./config.yaml:/config.yaml:ro
    command: ["-f", "/config.yaml"]

  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3001:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana-data:/var/lib/grafana

volumes:
  grafana-data:
```

## Дополнительные сведения {#learn-more}

{{< cards >}}
  {{< card path="/documentation/observability/metrics/grafana/" title="Панель Grafana" subtitle="Отображайте метрики agentgateway на готовой панели Grafana" >}}
  {{< card path="/documentation/observability/metrics/reference/" title="Справочник метрик" subtitle="Полный список метрик и меток agentgateway" >}}
{{< /cards >}}
