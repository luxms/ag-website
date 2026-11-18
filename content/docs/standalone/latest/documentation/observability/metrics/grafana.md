---
title: Grafana
weight: 40
description: "Отображайте метрики автономного agentgateway в Grafana с помощью готовой панели для установок из исполняемого файла, Docker и Helm."
aliases:
  - ../../../integrations/observability/grafana/
---

[Grafana](https://grafana.com/) — открытая платформа визуализации временных рядов в виде панелей, графиков и оповещений. Это стандартный способ отображения метрик agentgateway, собранных [Prometheus]({{< link-hextra path="/documentation/observability/metrics/prometheus/" >}}), с возможностью сопоставления метрик и трассировок при добавлении Jaeger вторым источником данных в тот же экземпляр Grafana.

Agentgateway предоставляет готовую панель автономного режима для установки из исполняемого файла, Docker и Helm. Она отображает запросы, задержки, трафик LLM и MCP и статистику выполнения без меток пространств имён, шлюзов и подов Kubernetes.

Используйте [запросы PromQL](#common-promql-queries) для добавления собственных панелей и оповещений.

## Перед началом {#before-you-begin}

[Настройте экземпляр Prometheus]({{< link-hextra path="/documentation/observability/metrics/prometheus/" >}}) для сбора метрик и передачи их в Grafana. При установке в Kubernetes не выполняйте очистку из того руководства до завершения этого: оба используют пространство имён `monitoring`.

> [!NOTE]
> Чарт `kube-prometheus-stack` уже устанавливает Grafana как сервис `kube-prometheus-stack-grafana`. Если вы настроили Prometheus этим чартом, пропустите шаги 1–3 и перенаправьте порт `svc/kube-prometheus-stack-grafana`. Получите пароль администратора командой `kubectl get secret -n monitoring kube-prometheus-stack-grafana -o jsonpath="{.data.admin-password}" | base64 --decode`.

## Использование Grafana в Kubernetes {#use-grafana-in-kubernetes}

Панель автономного режима показывает частоту запросов по статусу, маршруту и причине; задержки запросов; использование токенов LLM, время до первого токена и задержки между фрагментами; вызовы MCP и статистику выполнения. Для плоскости управления Kubernetes предусмотрена отдельная панель, требующая меток Kubernetes.

1. Добавьте репозиторий Helm Grafana и установите Grafana.
   ```sh
   helm repo add grafana https://grafana.github.io/helm-charts
   helm install grafana grafana/grafana -n monitoring --create-namespace
   ```

2. Убедитесь, что под Grafana работает.
   ```sh
   kubectl get pods -n monitoring
   ```

3. Получите пароль администратора Grafana.
   ```sh
   kubectl get secret -n monitoring grafana -o jsonpath="{.data.admin-password}" | base64 --decode
   ```

4. Перенаправьте порт Grafana для доступа к веб-интерфейсу.
   ```sh
   kubectl port-forward -n monitoring svc/grafana 3001:80
   ```

5. Откройте Grafana по адресу [http://localhost:3001](http://localhost:3001). Войдите с именем `admin` и паролем из предыдущего шага.

6. Добавьте источник данных Prometheus.
   1. Откройте **Connections** → **Add new connection**.
   2. Найдите и выберите плагин **Prometheus**, затем нажмите **Add new data source**.
   3. Укажите URL сервиса Prometheus в кластере, например `http://kube-prometheus-stack-prometheus.monitoring.svc.cluster.local:9090`.
   4. Нажмите **Save & Test**.

7. Скачайте JSON панели agentgateway.
   ```sh
   curl -L "https://raw.githubusercontent.com/agentgateway/agentgateway/v1.7.0/controller/install/helm/agentgateway-standalone/files/agentgateway-dashboard.json" \
     -o agentgateway-dashboard.json
   ```

8. В Grafana откройте **Dashboards** → **New** → **Import**.

9. Нажмите **Upload dashboard JSON file** и выберите `agentgateway-dashboard.json`.

10. Выберите источник данных Prometheus и нажмите **Import**.

11. По завершении удалите Grafana и пространство имён мониторинга.
    ```sh
    helm uninstall grafana -n monitoring
    kubectl delete namespace monitoring
    ```

## Grafana с исполняемым файлом или Docker {#use-grafana-with-binary-or-docker}

1. Запустите Grafana с помощью Docker.

   ```bash
   docker run -d --name grafana \
     -p 3001:3000 \
     grafana/grafana:latest
   ```

2. Откройте веб-интерфейс Grafana по адресу [http://localhost:3001](http://localhost:3001). Для входа используйте имя `admin` и пароль `admin`.

3. Добавьте источник данных Prometheus.
   1. Откройте **Connections** → **Add new connection**.
   2. Найдите и выберите плагин **Prometheus**, затем нажмите **Add new data source**.
   3. Задайте URL сервера Prometheus `http://host.docker.internal:9090`.
   4. Нажмите **Save & Test**.

4. Скачайте и импортируйте панель автономного режима.

   ```sh
   curl -L "https://raw.githubusercontent.com/agentgateway/agentgateway/v1.7.0/controller/install/helm/agentgateway-standalone/files/agentgateway-dashboard.json" \
     -o agentgateway-dashboard.json
   ```

   В Grafana откройте **Dashboards** → **New** → **Import**, загрузите JSON-файл, выберите источник данных Prometheus и нажмите **Import**. Панель не требует меток Kubernetes в метриках.

   Для добавления собственных панелей выберите **New dashboard**, добавьте визуализацию и введите один из [типовых запросов PromQL](#common-promql-queries) в режиме **Code** редактора запросов.

5. По завершении удалите контейнер Grafana.
   ```sh
   docker rm -f grafana
   ```

## Типовые запросы PromQL {#common-promql-queries}

Используйте эти запросы для создания собственных панелей и оповещений. Для ввода PromQL в Grafana переключите редактор запросов из **Builder** в **Code** переключателем в разделе запроса.

| Назначение | Запрос PromQL |
|----------|-------------|
| Частота запросов | `rate(agentgateway_requests_total[5m])` |
| Доля ошибок | `rate(agentgateway_requests_total{status=~"5.."}[5m]) / rate(agentgateway_requests_total[5m])` |
| Использование входных токенов LLM | `sum by (gen_ai_system, gen_ai_request_model) (rate(agentgateway_gen_ai_client_token_usage_sum{gen_ai_token_type="input"}[5m]))` |
| Время до первого токена (p95) | `histogram_quantile(0.95, rate(agentgateway_gen_ai_server_time_to_first_token_bucket[5m]))` |
| Частота вызовов MCP по инструментам | `sum by (server, resource) (rate(agentgateway_mcp_requests_total{method="tools/call"}[5m]))` |

## Источник данных Jaeger для трассировок {#add-a-jaeger-data-source-for-traces}

Чтобы сопоставлять метрики с трассировками в одном экземпляре Grafana:

1. Откройте **Connections** → **Add new connection**.
2. Найдите и выберите плагин **Jaeger**, затем нажмите **Add new data source**.
3. Укажите URL экземпляра Jaeger, например `http://jaeger:16686`.
4. Нажмите **Save & Test**.