
## Исходный код {#source-code}

* <https://github.com/agentgateway/agentgateway>

## Значения {#values}

| Ключ | Тип | Описание |
|-----|------|-------------|
| affinity | object | Правила affinity для размещения пода прокси agentgateway.<br/><br/>Значение по умолчанию: `{}`. |
| autoscaling | object | Настройка HorizontalPodAutoscaler для Deployment.<br/><br/>Значение по умолчанию: `{"annotations":{},"behavior":{},"enabled":false,"maxReplicas":3,"minReplicas":1,"targetCPUUtilizationPercentage":80,"targetMemoryUtilizationPercentage":80}`. |
| commonLabels | object | Дополнительные метки для всех ресурсов, создаваемых Helm-чартом.<br/><br/>Значение по умолчанию: `{}`. |
| config | object | Конфигурация автономного agentgateway в том же формате, что и локальный файл конфигурации. Изменения вне вложенного раздела 'config', а также изменения 'config.modelCatalog' применяются без перезапуска подов. Изменения остальных вложенных настроек 'config' вызывают перезапуск подов, поскольку agentgateway читает их только при запуске. Чарт управляет разделами 'config.storage' и 'config.database' на основе значения 'mode', поэтому не задавайте их здесь.<br/><br/>Значение по умолчанию: `{}`. |
| database.postgres.url | string | Строка подключения PostgreSQL, которую чарт помещает в ConfigMap. Обязательна в режиме database.<br/><br/>Значение по умолчанию: `""`. |
| dnsConfig | object | Настройки DNS пода прокси agentgateway, объединяемые с настройками, которые kubelet получает из dnsPolicy пода. Например, 'options: [{name: ndots, value: "3"}]'.<br/><br/>Значение по умолчанию: `{}`. |
| extraContainers | list | Дополнительные контейнеры для запуска в поде прокси agentgateway, например sidecar.<br/><br/>Значение по умолчанию: `[]`. |
| extraEnv | list | Дополнительные переменные окружения контейнера прокси agentgateway.<br/><br/>Значение по умолчанию: `[]`. |
| extraInitContainers | list | Дополнительные init-контейнеры для запуска в поде прокси agentgateway.<br/><br/>Значение по умолчанию: `[]`. |
| extraVolumeMounts | list | Дополнительные точки монтирования томов в контейнере прокси agentgateway.<br/><br/>Значение по умолчанию: `[]`. |
| extraVolumes | list | Дополнительные тома в поде прокси agentgateway.<br/><br/>Значение по умолчанию: `[]`. |
| fullnameOverride | string | Переопределение полного имени ресурсов, создаваемых Helm-чартом.<br/><br/>Значение по умолчанию: `""`. |
| gateway.extraServices | list | Дополнительные сервисы, выбирающие те же поды прокси agentgateway, например отдельный сервис для Admin UI.<br/><br/>Значение по умолчанию: `[]`. |
| gateway.service.allocateLoadBalancerNodePorts | string | Выделение портов узлов для сервиса балансировщика нагрузки.<br/><br/>Значение по умолчанию: `nil`. |
| gateway.service.annotations | object | Аннотации сервиса шлюза.<br/><br/>Значение по умолчанию: `{}`. |
| gateway.service.clusterIP | string | IP-адрес кластера, назначаемый сервису шлюза.<br/><br/>Значение по умолчанию: `""`. |
| gateway.service.clusterIPs | list | Список IP-адресов кластера, назначаемых сервису шлюза.<br/><br/>Значение по умолчанию: `[]`. |
| gateway.service.enabled | bool | Создание основного сервиса Kubernetes для слушателя шлюза с именем релиза Helm.<br/><br/>Значение по умолчанию: `true`. |
| gateway.service.externalIPs | list | Внешние IP-адреса, трафик с которых направляется в сервис шлюза.<br/><br/>Значение по умолчанию: `[]`. |
| gateway.service.externalName | string | Внешнее имя сервиса типа ExternalName.<br/><br/>Значение по умолчанию: `""`. |
| gateway.service.externalTrafficPolicy | string | Определяет, направляет ли сервис шлюза внешний трафик на конечные точки локального узла или всего кластера.<br/><br/>Значение по умолчанию: `""`. |
| gateway.service.extraLabels | object | Дополнительные метки сервиса шлюза.<br/><br/>Значение по умолчанию: `{}`. |
| gateway.service.healthCheckNodePort | string | Порт узла для проверки работоспособности балансировщиком нагрузки.<br/><br/>Значение по умолчанию: `nil`. |
| gateway.service.internalTrafficPolicy | string | Определяет, направляет ли сервис шлюза внутренний трафик на конечные точки локального узла или всего кластера.<br/><br/>Значение по умолчанию: `""`. |
| gateway.service.ipFamilies | list | Семейства IP-адресов, назначаемые сервису шлюза.<br/><br/>Значение по умолчанию: `[]`. |
| gateway.service.ipFamilyPolicy | string | Политика семейств IP-адресов сервиса шлюза.<br/><br/>Значение по умолчанию: `""`. |
| gateway.service.loadBalancerClass | string | Класс реализации балансировщика нагрузки для сервиса шлюза.<br/><br/>Значение по умолчанию: `""`. |
| gateway.service.loadBalancerIP | string | IP-адрес балансировщика нагрузки, запрашиваемый для сервиса шлюза.<br/><br/>Значение по умолчанию: `""`. |
| gateway.service.loadBalancerSourceRanges | list | Диапазоны IP-адресов клиентов, которым разрешён доступ к балансировщику нагрузки.<br/><br/>Значение по умолчанию: `[]`. |
| gateway.service.ports | list | Порты, публикуемые сервисом шлюза. Каждый целевой порт должен совпадать с портом слушателя в конфигурации agentgateway.<br/><br/>Значение по умолчанию: `[{"name":"http","port":80,"protocol":"TCP","targetPort":4000}]`. |
| gateway.service.publishNotReadyAddresses | bool | Отправка трафика на конечные точки сервиса шлюза, даже если поды ещё не готовы.<br/><br/>Значение по умолчанию: `false`. |
| gateway.service.sessionAffinity | string | Привязка сессий для сервиса шлюза.<br/><br/>Значение по умолчанию: `""`. |
| gateway.service.sessionAffinityConfig | object | Настройки привязки сессий для сервиса шлюза.<br/><br/>Значение по умолчанию: `{}`. |
| gateway.service.trafficDistribution | string | Предпочтительный способ распределения трафика для сервиса шлюза, например 'PreferClose'.<br/><br/>Значение по умолчанию: `""`. |
| gateway.service.type | string | Тип сервиса шлюза.<br/><br/>Значение по умолчанию: `"LoadBalancer"`. |
| image.pullPolicy | string | Политика загрузки образа прокси agentgateway.<br/><br/>Значение по умолчанию: `"IfNotPresent"`. |
| image.registry | string | Реестр, из которого загружается образ прокси agentgateway.<br/><br/>Значение по умолчанию: `"cr.agentgateway.dev"`. |
| image.repository | string | Репозиторий образа прокси agentgateway.<br/><br/>Значение по умолчанию: `"agentgateway"`. |
| image.tag | string | Тег образа прокси agentgateway. Если не задан, чарт использует свою версию приложения.<br/><br/>Значение по умолчанию: `""`. |
| imagePullSecrets | list | Список секретов, используемых Kubernetes при загрузке образа контейнера agentgateway из вашего частного реестра вместо стандартного реестра agentgateway.<br/><br/>Значение по умолчанию: `[]`. |
| mode | string | Способ сохранения конфигурации agentgateway. В режиме 'readonly' чарт предоставляет статическую конфигурацию из значения 'config' через ConfigMap только для чтения. В режиме 'database' чарт использует эту конфигурацию как базовую и сохраняет изменения, внесённые в Admin UI, в PostgreSQL.<br/><br/>Значение по умолчанию: `"readonly"`. |
| monitoring.annotations | object | Аннотации PodMonitor.<br/><br/>Значение по умолчанию: `{}`. |
| monitoring.enabled | bool | Включение интеграции, создающей PodMonitor и публикующей порт метрик контейнера.<br/><br/>Значение по умолчанию: `false`. |
| monitoring.extraLabels | object | Дополнительные метки PodMonitor.<br/><br/>Значение по умолчанию: `{}`. |
| monitoring.podMonitor.enabled | bool | Создание ресурса PodMonitor.<br/><br/>Значение по умолчанию: `true`. |
| monitoring.podMonitor.interval | string | Периодичность сбора метрик прокси agentgateway системой Prometheus.<br/><br/>Значение по умолчанию: `"15s"`. |
| monitoring.podMonitor.metricRelabelings | list | Правила изменения меток, применяемые к собранным метрикам перед приёмом. См. [документацию Prometheus по metric_relabel_configs](https://prometheus.io/docs/prometheus/latest/configuration/configuration/#metric_relabel_configs).<br/><br/>Значение по умолчанию: `[]`. |
| monitoring.podMonitor.relabelings | list | Правила изменения меток цели сбора перед приёмом метрик. См. [документацию Prometheus по relabel_config](https://prometheus.io/docs/prometheus/latest/configuration/configuration/#relabel_config).<br/><br/>Значение по умолчанию: `[]`. |
| monitoring.podMonitor.scrapeClassicHistograms | bool | Сбор классических гистограмм с традиционными интервалами.<br/><br/>Значение по умолчанию: `true`. |
| monitoring.podMonitor.scrapeNativeHistograms | bool | Сбор нативных гистограмм (экспоненциальных, с высоким разрешением). Требуется Prometheus >= v3.8.0.<br/><br/>Значение по умолчанию: `false`. |
| nameOverride | string | Переопределение базового имени релиза Helm, по умолчанию — 'agentgateway-standalone'.<br/><br/>Значение по умолчанию: `""`. |
| namespaceOverride | string | Установка ресурсов agentgateway в пространство имён, отличное от пространства имён релиза Helm.<br/><br/>Значение по умолчанию: `""`. |
| nodeSelector | object | Метки, которые должен иметь узел для размещения на нём пода прокси agentgateway.<br/><br/>Значение по умолчанию: `{}`. |
| oidc.cookieSecretName | string | Имя существующего секрета с ключом 'OIDC_COOKIE_SECRET'. По умолчанию — '<release name>-oidc'. Секрет обязателен, если 'oidc.enabled' равно true.<br/><br/>Значение по умолчанию: `""`. |
| oidc.enabled | bool | Передача переменной окружения с секретом cookie OIDC. Включите при настройке аутентификации OIDC.<br/><br/>Значение по умолчанию: `false`. |
| podAnnotations | object | Аннотации пода прокси agentgateway. Значения по умолчанию позволяют Prometheus собирать метрики с конечной точки прокси.<br/><br/>Значение по умолчанию: `{"prometheus.io/path":"/metrics","prometheus.io/port":"15020","prometheus.io/scrape":"true"}`. |
| podDisruptionBudget | object | podDisruptionBudget позволяет определить минимальное и максимальное число доступных подов при добровольных прерываниях работы.<br/><br/>Значение по умолчанию: `{"enabled":false,"maxUnavailable":"","minAvailable":1,"unhealthyPodEvictionPolicy":""}`. |
| podDisruptionBudget.maxUnavailable | string | Имеет приоритет над minAvailable, если задано ненулевое число или непустая строка.<br/><br/>Значение по умолчанию: `""`. |
| podDisruptionBudget.unhealthyPodEvictionPolicy | string | UnhealthyPodEvictionPolicy задаёт критерии, по которым неработоспособные поды могут рассматриваться для вытеснения.<br/><br/>Значение по умолчанию: `""`. |
| podLabels | object | Метки пода прокси agentgateway.<br/><br/>Значение по умолчанию: `{}`. |
| podSecurityContext | object | Контекст безопасности на уровне пода прокси agentgateway.<br/><br/>Значение по умолчанию: `{}`. |
| replicaCount | int | Количество запускаемых подов прокси agentgateway. Оба режима хранения поддерживают несколько реплик.<br/><br/>Значение по умолчанию: `1`. |
| resources | object | Запросы и ограничения вычислительных ресурсов контейнера прокси agentgateway.<br/><br/>Значение по умолчанию: `{"requests":{"cpu":"100m","memory":"128Mi"}}`. |
| revisionHistoryLimit | string | Количество сохраняемых старых ReplicaSet для отката Deployment. Если не задано, Kubernetes использует значение 10. Задайте 0, чтобы не хранить историю.<br/><br/>Значение по умолчанию: `nil`. |
| securityContext | object | Контекст безопасности на уровне контейнера прокси agentgateway.<br/><br/>Значение по умолчанию: `{"allowPrivilegeEscalation":false,"capabilities":{"drop":["ALL"]},"readOnlyRootFilesystem":true,"runAsNonRoot":true}`. |
| serviceAccount.annotations | object | Аннотации сервисной учётной записи. Используйте их для привязки облачной роли IAM к поду, например 'eks.amazonaws.com/role-arn' для IAM roles for service accounts (IRSA) в Amazon EKS или 'iam.gke.io/gcp-service-account' для Workload Identity в Google GKE.<br/><br/>Значение по умолчанию: `{}`. |
| serviceAccount.create | bool | Создание сервисной учётной записи для пода прокси agentgateway. Прокси не нужны права Kubernetes API, поэтому эта учётная запись служит только идентификатором пода, например для привязки облачной роли IAM или секретов загрузки образов. Задайте false, чтобы использовать учётную запись, управляемую вне чарта (например, если политика кластера запрещает релизам Helm создавать учётные записи), и укажите её в 'name'.<br/><br/>Значение по умолчанию: `true`. |
| serviceAccount.name | string | Имя сервисной учётной записи. Если 'create' равно true, задаёт имя создаваемой чартом учётной записи; по умолчанию совпадает с именем релиза Helm. Если 'create' равно false, должна быть указана существующая учётная запись в пространстве имён релиза, поскольку чарт её не создаёт. Если при 'create' равном false оставить значение незаданным, под использует учётную запись 'default' своего пространства имён.<br/><br/>Значение по умолчанию: `""`. |
| session.secretName | string | Имя существующего секрета с записью 'key', используемой как ключ сессии.<br/><br/>Значение по умолчанию: `""`. |
| strategy | object | Переопределение стратегии Kubernetes Deployment для прокси agentgateway.<br/><br/>Значение по умолчанию: `{}`. |
| tolerations | list | Допуски tolerations, применяемые к поду прокси agentgateway.<br/><br/>Значение по умолчанию: `[]`. |
