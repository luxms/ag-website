{{< reuse "agw-docs/snippets/review-table.md" >}} Подробнее см. в [справочнике Helm]({{< link-hextra path="/reference/helm/" >}}).

| Значение | Назначение |
| --- | --- |
| `replicaCount` | Запускает несколько подов прокси. |{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
| `session.secretName` | Читает ключ шифрования сеансов MCP из поля `key` существующего Secret. Чарт передаёт его в переменную среды прокси `SESSION_KEY`. |{{< /version >}}{{< version exclude-if="1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
| `podDisruptionBudget.enabled`, `podDisruptionBudget.minAvailable`, `podDisruptionBudget.maxUnavailable`, `podDisruptionBudget.unhealthyPodEvictionPolicy` | Создаёт PodDisruptionBudget для развёртываний прокси с несколькими репликами. Задайте `replicaCount` больше `1` или `autoscaling.minReplicas` больше `1`, если `autoscaling.enabled` равен `true`. Для одной реплики чарт не создаёт PodDisruptionBudget.{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}} Если `podDisruptionBudget.maxUnavailable` задан ненулевым числом или непустой строкой, чарт формирует `spec.maxUnavailable` и не добавляет `spec.minAvailable`.{{< /version >}} |{{< /version >}}
| `monitoring.enabled` | Создаёт PodMonitor и открывает порт метрик для Prometheus Operator. |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
| `monitoring.podMonitor.scrapeNativeHistograms`, `monitoring.podMonitor.scrapeClassicHistograms`, `monitoring.podMonitor.relabelings`, `monitoring.podMonitor.metricRelabelings` | Собирает нативные гистограммы и добавляет правила перемаркировки в PodMonitor. См. [Сбор нативных гистограмм]({{< link-hextra path="/documentation/observability/metrics/prometheus/#native-histograms" >}}) и [Перемаркировка собранных метрик]({{< link-hextra path="/documentation/observability/metrics/prometheus/#relabel-metrics" >}}). |{{< /version >}}
| `extraEnv`, `extraVolumes`, `extraVolumeMounts`, `extraContainers` | Добавляет переменные среды, монтирует секреты или запускает вспомогательные контейнеры. |{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
| `extraInitContainers` | Запускает контейнеры до запуска прокси. Задайте `restartPolicy: Always` для [встроенного вспомогательного контейнера](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/). |{{< /version >}}
| `imagePullSecrets` | Загружает образ прокси из частного реестра. |
| `image.registry`, `image.repository`, `image.tag` | Загружает образ прокси из другого реестра, например внутреннего зеркала. |
