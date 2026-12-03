```sh
if ! jq -en \
  --arg client_id "$COLLECTOR_CLIENT_ID" \
  --arg endpoint "$AZURE_MONITOR_OTLP_TRACES_ENDPOINT" \
  --arg otel_namespace "$OTEL_NAMESPACE" \
  --arg collector "$OTEL_COLLECTOR_NAME" \
  --arg service_account "$OTEL_SERVICE_ACCOUNT" \
  --arg image "$OTEL_COLLECTOR_IMAGE" '
    ($client_id | test("^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}$")) and
    ($endpoint | test("^https://[^|&\\\\[:space:]]+$")) and
    ($otel_namespace | test("^[a-z0-9]([-a-z0-9]*[a-z0-9])?$")) and
    all([$collector, $service_account][];
      test("^[a-z0-9]([-a-z0-9.]*[a-z0-9])?$")) and
    ($image | test("^[A-Za-z0-9][A-Za-z0-9._/:@-]*$"))' >/dev/null; then
  printf 'A Collector manifest substitution value is invalid.\n' >&2
  false
fi &&
kubectl create -f- <<EOF &&
apiVersion: v1
kind: ServiceAccount
metadata:
  name: ${OTEL_SERVICE_ACCOUNT}
  namespace: ${OTEL_NAMESPACE}
  annotations:
    azure.workload.identity/client-id: "${COLLECTOR_CLIENT_ID}"
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: ${OTEL_COLLECTOR_NAME}
  namespace: ${OTEL_NAMESPACE}
data:
  collector.yaml: |
    receivers:
      otlp:
        protocols:
          grpc:
            endpoint: 0.0.0.0:4317
    processors:
      memory_limiter:
        check_interval: 1s
        limit_mib: 256
        spike_limit_mib: 64
      batch:
        send_batch_size: 512
        timeout: 5s
    extensions:
      health_check:
        endpoint: 0.0.0.0:13133
      azure_auth:
        workload_identity:
          client_id: \${env:AZURE_CLIENT_ID}
          federated_token_file: \${env:AZURE_FEDERATED_TOKEN_FILE}
          tenant_id: \${env:AZURE_TENANT_ID}
        scopes:
          - https://monitor.azure.com/.default
    exporters:
      otlphttp/azuremonitor:
        traces_endpoint: \${env:AZURE_MONITOR_OTLP_TRACES_ENDPOINT}
        auth:
          authenticator: azure_auth
        sending_queue:
          enabled: true
          queue_size: 1000
        retry_on_failure:
          enabled: true
          initial_interval: 5s
          max_interval: 30s
          max_elapsed_time: 300s
    service:
      extensions: [health_check, azure_auth]
      pipelines:
        traces:
          receivers: [otlp]
          processors: [memory_limiter, batch]
          exporters: [otlphttp/azuremonitor]
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ${OTEL_COLLECTOR_NAME}
  namespace: ${OTEL_NAMESPACE}
  labels:
    app.kubernetes.io/name: ${OTEL_COLLECTOR_NAME}
spec:
  replicas: 1
  selector:
    matchLabels:
      app.kubernetes.io/name: ${OTEL_COLLECTOR_NAME}
  template:
    metadata:
      labels:
        app.kubernetes.io/name: ${OTEL_COLLECTOR_NAME}
        azure.workload.identity/use: "true"
    spec:
      serviceAccountName: ${OTEL_SERVICE_ACCOUNT}
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: collector
          image: ${OTEL_COLLECTOR_IMAGE}
          imagePullPolicy: IfNotPresent
          args: ["--config=/conf/collector.yaml"]
          env:
            - name: AZURE_MONITOR_OTLP_TRACES_ENDPOINT
              value: "${AZURE_MONITOR_OTLP_TRACES_ENDPOINT}"
          ports:
            - name: otlp-grpc
              containerPort: 4317
              protocol: TCP
            - name: health
              containerPort: 13133
              protocol: TCP
          readinessProbe:
            httpGet:
              path: /
              port: health
            initialDelaySeconds: 2
            periodSeconds: 5
          livenessProbe:
            httpGet:
              path: /
              port: health
            initialDelaySeconds: 10
            periodSeconds: 10
          resources:
            requests:
              cpu: 50m
              memory: 128Mi
            limits:
              cpu: 500m
              memory: 384Mi
          securityContext:
            allowPrivilegeEscalation: false
            capabilities:
              drop: ["ALL"]
            readOnlyRootFilesystem: true
          volumeMounts:
            - name: config
              mountPath: /conf
              readOnly: true
      volumes:
      - name: config
        configMap:
          name: ${OTEL_COLLECTOR_NAME}
---
apiVersion: v1
kind: Service
metadata:
  name: ${OTEL_COLLECTOR_NAME}
  namespace: ${OTEL_NAMESPACE}
spec:
  type: ClusterIP
  selector:
    app.kubernetes.io/name: ${OTEL_COLLECTOR_NAME}
  ports:
    - name: otlp-grpc
      port: 4317
      targetPort: otlp-grpc
      protocol: TCP
EOF
printf '%s\n' 'Collector objects created.'
```

Ожидаемый итоговый вывод после успешных проверок:

```text
Collector objects created.
```

| Поле | Описание |
| --- | --- |
| `ServiceAccount.metadata.name` и `metadata.namespace` | Формируют `system:serviceaccount:${OTEL_NAMESPACE}:${OTEL_SERVICE_ACCOUNT}`, соответствующий `COLLECTOR_SUBJECT`. |
| `ServiceAccount.metadata.annotations.azure.workload.identity/client-id` | Связывает сервисную учётную запись Kubernetes с назначенным пользователем удостоверением. Вебхук AKS Workload Identity добавляет `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` и `AZURE_FEDERATED_TOKEN_FILE`. |
| `ConfigMap.data.collector.yaml.receivers.otlp.protocols.grpc` | Принимает OTLP поверх gRPC на порту 4317. |
| `ConfigMap.data.collector.yaml.processors.memory_limiter` | Ограничивает нагрузку на память коллектора перед пакетированием спанов. |
| `ConfigMap.data.collector.yaml.processors.batch` | Отправляет пакеты размером до 512 элементов или через пять секунд. |
| `ConfigMap.data.collector.yaml.extensions.health_check` | Предоставляет проверку состояния коллектора на порту 13133 для проб пода. |
| `ConfigMap.data.collector.yaml.extensions.azure_auth.workload_identity` | Читает переменные среды, добавленные AKS Workload Identity. Не содержит секрета. |
| `ConfigMap.data.collector.yaml.extensions.azure_auth.scopes` | Запрашивает токен для области `https://monitor.azure.com/.default`. |
| `ConfigMap.data.collector.yaml.exporters.otlphttp/azuremonitor.traces_endpoint` | Отправляет только трассировки в нативную конечную точку DCR, сформированную ранее. |
| `ConfigMap.data.collector.yaml.exporters.otlphttp/azuremonitor.sending_queue` | Ставит в очередь до 1 000 ожидающих пакетов при замедлении экспорта. |
| `ConfigMap.data.collector.yaml.exporters.otlphttp/azuremonitor.retry_on_failure` | Повторяет временно неудавшиеся попытки экспорта в течение пяти минут. |
| `ConfigMap.data.collector.yaml.service.pipelines.traces` | Соединяет приёмник OTLP с обработчиками памяти и пакетирования, затем с экспортёром Azure Monitor. Конвейеров метрик и журналов нет. |
| `Deployment.spec.template.metadata.labels.azure.workload.identity/use` | Активирует изменяющий вебхук AKS Workload Identity для пода коллектора. |
| `Deployment.spec.template.spec.serviceAccountName` | Запускает под от `OTEL_SERVICE_ACCOUNT`, которому доверяют федеративные учётные данные. |
| `Deployment.spec.template.spec.containers[].image` | Использует `OTEL_COLLECTOR_IMAGE`, по умолчанию `otel/opentelemetry-collector-contrib:0.166.0`. Смена версии требует отдельной проверки совместимости; в рабочей среде фиксируйте неизменяемый digest. |
| `Deployment.spec.template.spec.containers[].env` | Передаёт нативную конечную точку трассировок OTLP. Вебхук добавляет три переменные среды Workload Identity. |
| `Deployment.spec.template.spec.containers[].readinessProbe` и `livenessProbe` | Проверяют расширение состояния коллектора на порту 13133. |
| `Deployment.spec.template.spec.securityContext` | Запускает под не от root со стандартным профилем seccomp среды выполнения. |
| `Deployment.spec.template.spec.containers[].securityContext` | Запрещает повышение привилегий, удаляет Linux capabilities и использует корневую файловую систему только для чтения. |
| `Deployment.spec.template.spec.containers[].resources` | Запрашивает 50 миллиядер и 128 МиБ с лимитом памяти 384 МиБ. Скорректируйте значения после измерения объёма трассировок. |
| `Service.spec.selector` и `spec.ports[].port` | Выбирают под коллектора и предоставляют его приёмник OTLP gRPC как `${OTEL_COLLECTOR_NAME}.${OTEL_NAMESPACE}.svc.cluster.local:4317`. |
