Экспортируйте метрики, журналы доступа и трассировки из существующего автономного Helm-релиза agentgateway в Azure Kubernetes Service (AKS) в Azure Monitor.

Каждый тип телеметрии поступает в Azure Monitor своим путём.

- Управляемый сервис Azure Monitor для Prometheus собирает метрики прокси через `PodMonitor`.
- Agentgateway записывает структурированные журналы доступа в stdout. Container Insights собирает stdout контейнера прокси и сохраняет каждую запись в таблице `ContainerLogV2` в Log Analytics.
- Прокси отправляет трассировки по OpenTelemetry Protocol (OTLP) и gRPC в OpenTelemetry Collector внутри кластера. Коллектор использует AKS Workload Identity для отправки трассировок в нативный приём Azure Monitor, который сохраняет спаны в таблице `OTelSpans` Log Analytics.

## Перед началом работы {#before-you-begin}

Перед началом проверьте наличие следующих ресурсов и разрешений.

- Существующий автономный Helm-релиз agentgateway в AKS. Это руководство обновляет пользовательские значения Helm и сохраняет резервную копию исходных значений.
- Значения чарта `nameOverride` и `namespaceOverride` в релизе должны оставаться незаданными. Проверки настройки останавливаются до изменений, если присутствует любое переопределение.
- Релиз должен задавать непустую карту `config` в пользовательских значениях Helm. Проверки отклоняют релизы, полагающиеся на стандартную конфигурацию чарта, включая релизы в режиме базы данных с пустым `config`. Добавление трассировки к таким релизам подавило бы их стандартные разделы шлюза, веб-интерфейса, LLM и MCP.
- Включённые на кластере [issuer OpenID Connect (OIDC)](https://learn.microsoft.com/azure/aks/use-oidc-issuer) и [AKS Workload Identity](https://learn.microsoft.com/azure/aks/workload-identity-deploy-cluster).
- Включённый на кластере [управляемый сервис Azure Monitor для Prometheus](https://learn.microsoft.com/azure/azure-monitor/containers/kubernetes-monitoring-enable).
- Включённый на кластере [Container Insights](https://learn.microsoft.com/azure/azure-monitor/containers/container-insights-overview) с потоком `Microsoft-ContainerLogV2` и сбором stdout.
- Журналы доступа со стандартными полями `http.status`, `trace.id` и `duration`. Проверка поддерживает текстовый формат и JSON.
- Работающие модель, провайдер и маршрут через существующий релиз, а также типичный успешный запрос. Это руководство не создаёт и не изменяет модели, провайдеров или маршруты.
- Локально установленные Azure CLI (проверено с версией 2.85.0), `kubectl`, `jq`, `helm`, `curl` и OpenSSL. Войдите в Azure и настройте `kubectl` для целевого кластера.
- Разрешения Azure на создание, получение, перечисление и обновление `Microsoft.OperationalInsights/workspaces`, `Microsoft.Insights/dataCollectionEndpoints`, `Microsoft.Insights/dataCollectionRules`, `Microsoft.ManagedIdentity/userAssignedIdentities` и полного типа ресурса `Microsoft.ManagedIdentity/userAssignedIdentities/federatedIdentityCredentials`.
- `Microsoft.ContainerService/managedClusters/read` для кластера AKS.
- `Microsoft.Authorization/roleAssignments/read` и `Microsoft.Authorization/roleAssignments/write` в области Data Collection Rule (DCR).
- Встроенная роль `Monitoring Data Reader` в рабочей области Azure Monitor, связанной с AKS, для запросов управляемого Prometheus.
- Встроенная роль `Log Analytics Reader` или эквивалентное право запросов в рабочих областях Log Analytics, используемых для журналов доступа и трассировок.
- Доступ Kubernetes на чтение Custom Resource Definition (CRD) `podmonitors.azmonitoring.coreos.com`.
- Доступ Kubernetes get, list, create и patch для именованных объектов `PodMonitor`, `ServiceAccount`, `ConfigMap`, `Deployment`, `Service` и `NetworkPolicy`, используемых в руководстве.
- Доступ Kubernetes get и list для подов автономного шлюза и коллектора, доступ на чтение их журналов и watch для двух Deployment.
- Доступ Kubernetes get для Namespace уровня кластера, выбранного через `OTEL_NAMESPACE` (по умолчанию `otel-system`). Если пространство имён отсутствует, также нужен create для именно этого Namespace.

> [!IMPORTANT]
> Выбирайте незанятые имена ресурсов Azure и объектов Kubernetes, создаваемых в этом руководстве. Проверки настройки останавливаются, если такие имена уже существуют.

Выполняйте блоки команд по порядку в сессии Bash или Zsh. Если блок возвращает ненулевой статус, остановитесь и устраните ошибку перед продолжением.

## Настройка переменных среды {#set-environment-variables}

Задайте имена подписки, группы ресурсов и кластера и определите существующий автономный релиз. Выберите незанятые имена рабочей области Log Analytics, Data Collection Endpoint (DCE), DCR и удостоверения коллектора. В описаниях используются стандартное пространство имён `otel-system` и имена `otel-collector`. Команды используют ваши значения, в том числе для субъекта Workload Identity.

```sh
export SUBSCRIPTION_ID="<subscription-id>"
export RESOURCE_GROUP="<existing-resource-group>"
export LOCATION="<azure-region>"
export AKS_CLUSTER="<aks-cluster-name>"
export STANDALONE_NAMESPACE="<standalone-namespace>"
export STANDALONE_RELEASE="<existing-standalone-release>"
export STANDALONE_CHART='{{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}}'
export LOG_ANALYTICS_WORKSPACE="agw-law"
export DATA_COLLECTION_ENDPOINT="agw-dce"
export DATA_COLLECTION_RULE="agw-dcr"
export COLLECTOR_IDENTITY="agw-otel"
export FEDERATED_CREDENTIAL_NAME="agentgateway-otel-collector"
export OTEL_NAMESPACE="otel-system"
export OTEL_COLLECTOR_NAME="otel-collector"
export OTEL_SERVICE_ACCOUNT="otel-collector"
export OTEL_NETWORK_POLICY="otel-collector-ingress"
export OTEL_COLLECTOR_IMAGE="otel/opentelemetry-collector-contrib:0.148.0"
export STANDALONE_POD_MONITOR="agentgateway-standalone-azure-monitor"
export STANDALONE_LABEL_SELECTOR="app.kubernetes.io/name=agentgateway-standalone,app.kubernetes.io/instance=${STANDALONE_RELEASE},app.kubernetes.io/component=standalone"
unset AZURE_NAME_PREFLIGHT_PASSED

if ! jq -en \
  --arg subscription "$SUBSCRIPTION_ID" \
  --arg resource_group "$RESOURCE_GROUP" \
  --arg location "$LOCATION" \
  --arg cluster "$AKS_CLUSTER" \
  --arg namespace "$STANDALONE_NAMESPACE" \
  --arg release "$STANDALONE_RELEASE" \
  --arg workspace "$LOG_ANALYTICS_WORKSPACE" \
  --arg dce "$DATA_COLLECTION_ENDPOINT" \
  --arg dcr "$DATA_COLLECTION_RULE" \
  --arg identity "$COLLECTOR_IDENTITY" \
  --arg otel_namespace "$OTEL_NAMESPACE" \
  --arg collector "$OTEL_COLLECTOR_NAME" \
  --arg service_account "$OTEL_SERVICE_ACCOUNT" \
  --arg network_policy "$OTEL_NETWORK_POLICY" \
  --arg pod_monitor "$STANDALONE_POD_MONITOR" '
    all([$subscription, $resource_group, $location, $cluster, $workspace, $dce, $dcr, $identity][];
      (length > 0) and (startswith("<") | not)) and
    ($namespace | test("^[a-z0-9]([-a-z0-9]*[a-z0-9])?$")) and
    ($release | test("^[a-z0-9]([-a-z0-9]*[a-z0-9])?$")) and
    all([$otel_namespace, $collector, $service_account, $network_policy, $pod_monitor][];
      test("^[a-z0-9]([-a-z0-9.]*[a-z0-9])?$"))' >/dev/null; then
  printf 'Replace every placeholder and use valid Kubernetes resource names.\n' >&2
  false
fi &&
az account set --subscription "$SUBSCRIPTION_ID" &&
kubectl config current-context &&
if ! release_values="$(helm get values "$STANDALONE_RELEASE" \
  --namespace "$STANDALONE_NAMESPACE" \
  --output json)"; then
  printf 'Unable to read the standalone release values.\n' >&2
  false
fi &&
if ! jq -e '
    (. // {}) as $values |
    (($values.nameOverride // "") == "") and
    (($values.namespaceOverride // "") == "")' \
  <<<"$release_values" >/dev/null; then
  printf 'This guide requires nameOverride and namespaceOverride to be unset.\n' >&2
  false
fi &&
if ! jq -e '.config | type == "object" and length > 0' \
  <<<"$release_values" >/dev/null; then
  printf 'This guide requires a nonempty config mapping in Helm user values.\n' >&2
  false
fi &&
if ! deployment_json="$(kubectl get deployments.apps \
  --namespace "$STANDALONE_NAMESPACE" \
  --selector "$STANDALONE_LABEL_SELECTOR" \
  --output json)"; then
  printf 'Unable to list the selected standalone Deployment.\n' >&2
  false
fi &&
deployment_count="$(jq -er '.items | length' <<<"$deployment_json")" &&
if [ "$deployment_count" -ne 1 ]; then
  printf 'Expected exactly one standalone Deployment, found %s.\n' "$deployment_count" >&2
  false
fi &&
STANDALONE_DEPLOYMENT="$(jq -er '.items[0].metadata.name | select(length > 0)' \
  <<<"$deployment_json")" &&
export STANDALONE_DEPLOYMENT &&
printf '%s\n' 'Standalone release prerequisites verified.'
```

Ожидаемый итоговый вывод после успешных проверок:

```text
Standalone release prerequisites verified.
```

Команды находят Deployment по всем трём меткам чарта. `NetworkPolicy` коллектора и `PodMonitor` метрик также используют метку релиза `app.kubernetes.io/instance` для выбора его подов.

## Создание ресурсов нативных трассировок OTLP {#create-the-native-otlp-trace-resources}

{{< reuse "agw-docs/snippets/azure-monitor-trace-resources.md" >}}

## Настройка Workload Identity для коллектора {#configure-workload-identity-for-the-collector}

{{< reuse "agw-docs/snippets/azure-monitor-workload-identity.md" >}}

## Развёртывание OpenTelemetry Collector {#deploy-the-opentelemetry-collector}

Коллектор принимает OTLP поверх gRPC на порту 4317 и экспортирует только трассировки. Для автономного Helm-развёртывания `ReferenceGrant` не нужен.

1. Проверьте, существует ли пространство имён коллектора, и при необходимости создайте его. Команды оставляют существующее пространство имён без изменений и останавливаются при ошибке поиска.

   ```sh
   namespace_state="$(kubectl get namespace "$OTEL_NAMESPACE" \
     --ignore-not-found --output name)" &&
   if [ -z "$namespace_state" ]; then
     kubectl create namespace "$OTEL_NAMESPACE"
   fi &&
   printf '%s\n' 'Collector namespace is ready.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Collector namespace is ready.
   ```

2. Убедитесь, что имена объектов коллектора свободны. Команды останавливаются, если объект уже существует или ошибка API либо RBAC мешает проверке.

   ```sh
   (
     while read -r resource_type resource_name; do
       object_state="$(kubectl get "$resource_type" "$resource_name" \
         --namespace "$OTEL_NAMESPACE" --ignore-not-found --output name)" || exit 1
       if [ -n "$object_state" ]; then
         printf 'Resource already exists: %s\n' "$object_state" >&2
         exit 1
       fi
     done <<EOF
   serviceaccounts ${OTEL_SERVICE_ACCOUNT}
   configmaps ${OTEL_COLLECTOR_NAME}
   deployments.apps ${OTEL_COLLECTOR_NAME}
   services ${OTEL_COLLECTOR_NAME}
   networkpolicies.networking.k8s.io ${OTEL_NETWORK_POLICY}
   EOF
   ) &&
   printf '%s\n' 'Collector object names are available.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Collector object names are available.
   ```

3. Ограничьте входящий трафик коллектора подами автономного релиза. Создайте политику до коллектора, чтобы ограничение действовало с момента запуска его пода.

   ```sh
   if ! jq -en \
     --arg standalone_namespace "$STANDALONE_NAMESPACE" \
     --arg release "$STANDALONE_RELEASE" \
     --arg otel_namespace "$OTEL_NAMESPACE" \
     --arg collector "$OTEL_COLLECTOR_NAME" \
     --arg network_policy "$OTEL_NETWORK_POLICY" '
       all([$standalone_namespace, $release, $otel_namespace, $collector, $network_policy][];
         test("^[a-z0-9]([-a-z0-9.]*[a-z0-9])?$"))' >/dev/null; then
     printf 'A NetworkPolicy substitution value is invalid.\n' >&2
     false
   fi &&
   kubectl create -f- <<EOF &&
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: ${OTEL_NETWORK_POLICY}
     namespace: ${OTEL_NAMESPACE}
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: ${OTEL_COLLECTOR_NAME}
     policyTypes: [Ingress]
     ingress:
       - from:
           - namespaceSelector:
               matchLabels:
                 kubernetes.io/metadata.name: ${STANDALONE_NAMESPACE}
             podSelector:
               matchLabels:
                 app.kubernetes.io/name: agentgateway-standalone
                 app.kubernetes.io/instance: ${STANDALONE_RELEASE}
                 app.kubernetes.io/component: standalone
         ports:
           - protocol: TCP
             port: 4317
   EOF
   printf '%s\n' 'Collector network policy created.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Collector network policy created.
   ```

   | Поле | Описание |
   | --- | --- |
   | `NetworkPolicy.spec.ingress` | Разрешает порт 4317 только из подов выбранного автономного пространства имён со всеми тремя метками релиза. Сетевой плагин должен обеспечивать применение Kubernetes NetworkPolicy. |

4. Примените манифест коллектора. Оболочка подставляет переменные настройки, а экранированные выражения, такие как `\${env:AZURE_CLIENT_ID}`, остаются буквальными для подстановки коллектором.

   {{< reuse "agw-docs/snippets/azure-monitor-collector-manifest.md" >}}

## Настройка значений автономного Helm-релиза {#configure-standalone-helm-values}

`randomSampling: true` выбирает для трассировки каждый запрос без входящего контекста трассировки. Это увеличивает накладные расходы прокси и объём приёма Azure. Используйте настройку при проверке. Для постоянной работы выберите политику выборки под свой трафик, например `randomSampling: false` с входящим контекстом, помеченным для трассировки.

`clientSampling: true` учитывает флаг sampled во входящем заголовке W3C `traceparent`. Оставьте его включённым для проверки. Задайте `clientSampling` равным `false`, чтобы запретить клиентам запрашивать трассировки. Тогда запросы с входящим контекстом, помеченным для трассировки, останутся без трассировки, даже если `randomSampling` равен `true`.

Сохраните резервную копию пользовательских значений с помощью `helm get values` без `--all`, затем объедините настройки наблюдаемости с этими значениями. Команды отклоняют отсутствующий или пустой `config` до обновления релиза. Оба файла — открытые текстовые копии пользовательских значений Helm, которые могут содержать учётные данные провайдеров. `mktemp` делает их читаемыми только вами, а очистка удаляет их. Выполните блок один раз. Он отказывается повторно выполняться в той же оболочке или для релиза, уже отправляющего трассировки этому коллектору, поэтому повторный запуск не заменит исходную резервную копию.

```sh
if [ -s "${HELM_VALUES_BACKUP:-}" ]; then
  printf 'A values backup from an earlier run exists at %s. Keep it for cleanup and do not rerun this block.\n' "$HELM_VALUES_BACKUP" >&2
  false
fi &&
HELM_VALUES_BACKUP="$(mktemp "${TMPDIR:-/tmp}/agentgateway-user-values.XXXXXX")" &&
HELM_MERGED_VALUES="$(mktemp "${TMPDIR:-/tmp}/agentgateway-merged-values.XXXXXX")" &&
export HELM_VALUES_BACKUP HELM_MERGED_VALUES &&
metadata="$(helm get metadata "$STANDALONE_RELEASE" \
  --namespace "$STANDALONE_NAMESPACE"  -o json)" &&
STANDALONE_CHART_VERSION="$(jq -er '.version | select(length > 0)' \
  <<<"$metadata")" &&
STANDALONE_ORIGINAL_REVISION="$(jq -er '.revision' <<<"$metadata")" &&
export STANDALONE_CHART_VERSION STANDALONE_ORIGINAL_REVISION &&
raw_values="$(helm get values "$STANDALONE_RELEASE" \
  --namespace "$STANDALONE_NAMESPACE"  -o json)" &&
if ! jq -e '.config | type == "object" and length > 0' \
  <<<"$raw_values" >/dev/null; then
  printf 'This guide requires a nonempty config mapping in Helm user values.\n' >&2
  false
fi &&
collector_host="${OTEL_COLLECTOR_NAME}.${OTEL_NAMESPACE}.svc.cluster.local:4317" &&
if jq -e --arg host "$collector_host" \
  '.config.frontendPolicies.tracing.host == $host' <<<"$raw_values" >/dev/null; then
  printf 'The release already sends traces to this Collector. Restore the original values before rerunning this block.\n' >&2
  false
fi &&
if jq -e '.config.frontendPolicies.tracing != null or .config.config.tracing != null' \
  <<<"$raw_values" >/dev/null; then
  printf 'The release already exports traces. Remove or migrate that exporter before using this guide.\n' >&2
  false
fi &&
if jq -e '.monitoring.podMonitor.enabled == true' <<<"$raw_values" >/dev/null; then
  printf 'The release enables the chart PodMonitor. This guide replaces it with an Azure Monitor PodMonitor; disable it first.\n' >&2
  false
fi &&
printf '%s\n' "$raw_values" >"$HELM_VALUES_BACKUP" &&
merged_values="$(jq -ce --arg namespace "$STANDALONE_NAMESPACE" \
  --arg host "$collector_host" '
  (. // {}) as $values |
  ($values.extraEnv // []) as $existing_env |
  $values |
  .extraEnv = (
    $existing_env |
    map(select(
      .name != "OTEL_SERVICE_NAME" and
      .name != "OTEL_RESOURCE_ATTRIBUTES"
    )) + [
      {name: "OTEL_SERVICE_NAME", value: "agentgateway-standalone"},
      {
        name: "OTEL_RESOURCE_ATTRIBUTES",
        value: ("service.namespace=" + $namespace)
      }
    ]
  ) |
  .monitoring = (($values.monitoring // {}) * {
    enabled: true,
    podMonitor: (($values.monitoring.podMonitor // {}) * {enabled: false})
  }) |
  del(.config.config.tracing) |
  .config.frontendPolicies.tracing = {
    host: $host,
    protocol: "grpc",
    randomSampling: true,
    clientSampling: true
  }' "$HELM_VALUES_BACKUP")" &&
printf '%s\n' "$merged_values" >"$HELM_MERGED_VALUES" &&
if ! jq -e --arg namespace "$STANDALONE_NAMESPACE" \
  --arg host "$collector_host" '
  .monitoring.enabled == true and
  .monitoring.podMonitor.enabled == false and
  ([.extraEnv[] | select(.name == "OTEL_SERVICE_NAME" and
    .value == "agentgateway-standalone")] | length) == 1 and
  ([.extraEnv[] | select(.name == "OTEL_RESOURCE_ATTRIBUTES" and
    .value == ("service.namespace=" + $namespace))] | length) == 1 and
  .config.config.tracing == null and
  .config.frontendPolicies.tracing.host == $host and
  .config.frontendPolicies.tracing.protocol == "grpc" and
  .config.frontendPolicies.tracing.randomSampling == true and
  .config.frontendPolicies.tracing.clientSampling == true and
  (.config.frontendPolicies.tracing | keys | sort) ==
    ["clientSampling", "host", "protocol", "randomSampling"]' "$HELM_MERGED_VALUES" >/dev/null; then
  printf 'The merged Helm values failed validation.\n' >&2
  false
fi &&
helm upgrade --install "$STANDALONE_RELEASE" "$STANDALONE_CHART" \
  --version "$STANDALONE_CHART_VERSION" \
  --namespace "$STANDALONE_NAMESPACE" \
  --reset-values \
  --values "$HELM_MERGED_VALUES" \
  --atomic \
  --wait \
  --timeout 5m &&
kubectl rollout status deployment/"$STANDALONE_DEPLOYMENT" \
  --namespace "$STANDALONE_NAMESPACE" \
  --timeout=5m &&
printf 'Release revision before this change: %s\n' "$STANDALONE_ORIGINAL_REVISION" &&
printf '%s\n' 'Standalone observability values applied.'
```

Ожидаемый итоговый вывод после успешных проверок с номером ревизии вашего релиза:

```text
Release revision before this change: <revision>
Standalone observability values applied.
```

Запишите выведенную ревизию. Если вы потеряете эту оболочку, при очистке можно откатить релиз к ней с помощью истории Helm.

Используйте `--reset-values` с объединённым JSON. Не используйте `--reuse-values` с этим наложением списка. Объединённые значения сохраняют посторонние настройки и записи `extraEnv`, заменяя две именованные записи OpenTelemetry и блок трассировки.

Наложение задаёт `frontendPolicies.tracing`. Настройка отказывается работать с релизом, уже задающим `frontendPolicies.tracing` или устаревшее `config.tracing`, поэтому существующий экспортёр никогда не заменяется. Его явные хост и протокол имеют приоритет над настройками экспортёра в среде. Сохраняйте `HELM_VALUES_BACKUP`, пока релиз не станет работоспособным, чтобы исходные значения были доступны при неудачном обновлении.

| Настройка | Действие |
| --- | --- |
| `monitoring.enabled: true` | Предоставляет именованный порт `metrics`, используемый `PodMonitor`. |
| `monitoring.podMonitor.enabled: false` | Предотвращает создание второго монитора чартом. |
| `OTEL_SERVICE_NAME=agentgateway-standalone` | Задаёт значение Azure `ServiceName`, используемое при проверке трассировки. |
| `OTEL_RESOURCE_ATTRIBUTES=service.namespace=<standalone namespace>` | Задаёт значение Azure `ServiceNamespace` равным выбранному пространству имён. |
| `frontendPolicies.tracing.host` | Отправляет спаны в Service коллектора внутри кластера на порту 4317. |
| `frontendPolicies.tracing.protocol: grpc` | Использует OTLP поверх gRPC между agentgateway и коллектором. |
| `frontendPolicies.tracing.randomSampling: true` | Выбирает запросы без входящего решения о выборке в течение этой проверки. |
| `frontendPolicies.tracing.clientSampling: true` | Учитывает флаг sampled во входящем заголовке W3C `traceparent` проверочного запроса. |

## Экспорт метрик в управляемый Prometheus {#export-metrics-to-managed-prometheus}

Управляемый Prometheus опрашивает автономные поды напрямую.

1. Создайте PodMonitor автономного релиза после открытия порта метрик через Helm. Команды сначала проверяют полное имя CRD и останавливаются, если CRD отсутствует или нет права его читать.

   ```sh
   crd_state="$(kubectl get crd  podmonitors.azmonitoring.coreos.com \
     --output name)" &&
   if [ "$crd_state" != "customresourcedefinition.apiextensions.k8s.io/podmonitors.azmonitoring.coreos.com" ]; then
     printf 'The Azure Monitor PodMonitor CRD is unavailable.\n' >&2
     false
   fi &&
   object_state="$(kubectl get podmonitors.azmonitoring.coreos.com "$STANDALONE_POD_MONITOR" \
     --namespace "$STANDALONE_NAMESPACE" \
     --ignore-not-found \
     --output name)" &&
   if [ -n "$object_state" ]; then
     printf 'Refusing to overwrite existing object: %s.\n' "$object_state" >&2
     false
   fi &&
   kubectl create -f- <<EOF &&
   apiVersion: azmonitoring.coreos.com/v1
   kind: PodMonitor
   metadata:
     name: ${STANDALONE_POD_MONITOR}
     namespace: ${STANDALONE_NAMESPACE}
   spec:
     selector:
       matchLabels:
         app.kubernetes.io/name: agentgateway-standalone
         app.kubernetes.io/instance: ${STANDALONE_RELEASE}
         app.kubernetes.io/component: standalone
     podMetricsEndpoints:
       - port: metrics
         path: /metrics
         interval: 15s
   EOF
   printf '%s\n' 'Standalone monitor created.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Standalone monitor created.
   ```

   | Поле | Описание |
   | --- | --- |
   | `metadata.namespace` | Ограничивает обнаружение выбранным автономным пространством имён. |
   | `spec.selector.matchLabels` | Выбирает автономные поды по имени, экземпляру на основе релиза и компоненту. |
   | `podMetricsEndpoints[].port` | Выбирает порт контейнера с именем `metrics`. Это имя порта, а не номер. |
   | `podMetricsEndpoints[].path` | Опрашивает `/metrics`. |
   | `podMetricsEndpoints[].interval` | Запрашивает сбор каждые 15 секунд. |

2. Найдите все готовые поды автономного релиза и выведите запросы PromQL. Сгенерированный PromQL точно соответствует этим именам подов, поэтому запросы охватывают каждую готовую реплику.

   ```sh
   pods_json="$(kubectl get pods \
     --namespace "$STANDALONE_NAMESPACE" \
     --selector "$STANDALONE_LABEL_SELECTOR" \
     --output json)" &&
   STANDALONE_PODS_JSON="$(jq -ce '
     [.items[] |
       select(.metadata.deletionTimestamp == null) |
       select(any(.status.conditions[]?;
         .type == "Ready" and .status == "True")) |
       .metadata.name] |
     sort' <<<"$pods_json")" &&
   if [ "$STANDALONE_PODS_JSON" = "[]" ]; then
     printf 'No ready standalone pods were found.\n' >&2
     false
   fi &&
   STANDALONE_READY_POD_COUNT="$(jq -er 'length' \
     <<<"$STANDALONE_PODS_JSON")" &&
   STANDALONE_POD_REGEX="$(jq -er \
     'map(gsub("\\."; "\\.")) | join("|") | select(length > 0) | @json' \
     <<<"$STANDALONE_PODS_JSON")" &&
   export STANDALONE_PODS_JSON STANDALONE_READY_POD_COUNT STANDALONE_POD_REGEX &&
   printf 'count(up{namespace="%s",pod=~%s,endpoint="metrics"} == 1)\n' \
     "$STANDALONE_NAMESPACE" "$STANDALONE_POD_REGEX" &&
   printf 'sum(agentgateway_requests_total{namespace="%s",pod=~%s}) or vector(0)\n' \
     "$STANDALONE_NAMESPACE" "$STANDALONE_POD_REGEX"
   ```

3. Выполните оба выведенных выражения PromQL в интерфейсе запросов рабочей области Azure Monitor, связанной с AKS. Убедитесь, что первый результат равен `STANDALONE_READY_POD_COUNT`, и запишите суммарный счётчик запросов.

4. Отправьте типичный успешный запрос через существующий маршрут. Подождите несколько 15-секундных интервалов сбора управляемого Prometheus, затем повторите запрос суммарного счётчика и убедитесь, что значение выросло.

## Проверка нативных трассировок OTLP {#verify-native-otlp-traces}

Нативный приём Azure Monitor может занимать до 15 минут.

1. Дождитесь Deployment коллектора и автономного шлюза, затем изучите имена переменных среды Workload Identity коллектора. Выражение `jq` проверяет только имена переменных. Оно не выводит проецируемый токен или содержимое файла токена.

   ```sh
   kubectl rollout status deployment/"$OTEL_COLLECTOR_NAME" \
     --namespace "$OTEL_NAMESPACE" \
     --timeout=5m &&
   kubectl rollout status deployment/"$STANDALONE_DEPLOYMENT" \
     --namespace "$STANDALONE_NAMESPACE" \
     --timeout=5m &&
   collector_pods="$(kubectl get pods \
     --namespace "$OTEL_NAMESPACE" \
     --selector "app.kubernetes.io/name=${OTEL_COLLECTOR_NAME}" \
     --output json)" &&
   if ! jq -e '
     (.items | length) == 1 and
     ([.items[0].spec.containers[] |
       select(.name == "collector") |
       .env[]?.name] as $names |
     [
       "AZURE_MONITOR_OTLP_TRACES_ENDPOINT",
       "AZURE_CLIENT_ID",
       "AZURE_TENANT_ID",
       "AZURE_FEDERATED_TOKEN_FILE"
     ] as $required |
     all($required[]; . as $name | $names | index($name) != null))' \
     <<<"$collector_pods" >/dev/null; then
     printf 'The Collector pod is missing Workload Identity or trace endpoint settings.\n' >&2
     false
   fi &&
   printf '%s\n' 'Collector Workload Identity injection verified.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Collector Workload Identity injection verified.
   ```

2. Отправьте типичный запрос с включённой выборкой через существующий маршрут. Задайте URL и файл JSON запроса, используя метод, путь, тело и не относящиеся к телеметрии заголовки, которые уже требует маршрут. Не сохраняйте учётные данные в истории оболочки и локальных файлах запросов, если клиент поддерживает более безопасное хранение.

   ```sh
   export STANDALONE_REQUEST_URL="<existing-standalone-route-url>"
   export STANDALONE_REQUEST_FILE="<path-to-representative-request.json>"

   TRACE_ID="$(openssl rand -hex 16)" &&
   PARENT_SPAN_ID="$(openssl rand -hex 8)" &&
   export TRACE_ID PARENT_SPAN_ID &&
   if ! jq -en \
     --arg trace "$TRACE_ID" \
     --arg parent "$PARENT_SPAN_ID" \
     --arg url "$STANDALONE_REQUEST_URL" '
       ($trace | test("^[0-9a-f]{32}$")) and
       ($parent | test("^[0-9a-f]{16}$")) and
       ($url | test("^https?://"))' >/dev/null; then
     printf 'The generated trace ID, span ID, or request URL is invalid.\n' >&2
     false
   fi &&
   if [ ! -f "$STANDALONE_REQUEST_FILE" ]; then
     printf 'Representative request file not found.\n' >&2
     false
   fi &&
   ACCESS_LOG_START="$(date -u +%Y-%m-%dT%H:%M:%SZ)" &&
   export ACCESS_LOG_START &&
   HTTP_STATUS="$(curl --silent --show-error \
     --output /dev/null \
     --write-out '%{http_code}' \
     --connect-timeout 15 \
     --max-time 180 \
     --header 'content-type: application/json' \
     --header "traceparent: 00-${TRACE_ID}-${PARENT_SPAN_ID}-01" \
     --data-binary "@${STANDALONE_REQUEST_FILE}" "$STANDALONE_REQUEST_URL")" &&
   case "$HTTP_STATUS" in
     2??) printf 'Representative request returned HTTP %s.\n' "$HTTP_STATUS" ;;
     *)
       printf 'Representative request returned HTTP %s, expected 2xx.\n' "$HTTP_STATUS" >&2
       false
       ;;
   esac &&
   export HTTP_STATUS
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Representative request returned HTTP 200.
   ```

3. Найдите спаны запроса в Azure Monitor с помощью следующего запроса Kusto Query Language (KQL), сопоставляющего идентификатор трассировки в нижнем регистре и удостоверение сервиса. Повторяйте весь блок команд до успеха или до истечения 15 минут.

   ```sh
   TRACE_QUERY="$(jq -nr \
     --arg trace_id "$TRACE_ID" \
     --arg namespace "$STANDALONE_NAMESPACE" '
     "OTelSpans\n" +
     "| where TimeGenerated > ago(30m)\n" +
     "| where tolower(TraceId) == \"" + ($trace_id | ascii_downcase) + "\"\n" +
     "| where ServiceName == \"agentgateway-standalone\"\n" +
     "| where ServiceNamespace == \"" + $namespace + "\"\n" +
     "| project TraceId=tolower(TraceId), SpanId, DurationMs, ServiceName, ServiceNamespace, Attributes, TimeGenerated"
   ')" &&
   TRACE_ROWS="$(az monitor log-analytics query \
     --workspace "$LOG_ANALYTICS_WORKSPACE_ID" \
     --analytics-query "$TRACE_QUERY" \
     --timespan PT30M \
     --output json \
     --only-show-errors)" &&
   if ! jq -e \
     --arg trace "$TRACE_ID" \
     --arg namespace "$STANDALONE_NAMESPACE" '
     def attrs:
       if (.Attributes | type) == "object"
       then .Attributes
       else (.Attributes | fromjson? // {})
       end;
     [
       "llm.prompt",
       "llm.completion",
       "gen_ai.input.messages",
       "gen_ai.output.messages",
       "request.body",
       "response.body",
       "authorization"
     ] as $forbidden |
     length > 0 and
     all(.[];
       .TraceId == ($trace | ascii_downcase) and
       (.SpanId // "") != "" and
       .DurationMs > 0 and
       .ServiceName == "agentgateway-standalone" and
       .ServiceNamespace == $namespace) and
     any(.[];
       attrs as $attributes |
       $attributes | has("gen_ai.provider.name") and
       (has("gen_ai.request.model") or has("gen_ai.response.model"))) and
     all(.[];
       attrs as $attributes |
       all($forbidden[]; . as $key | $attributes | has($key) | not))' \
     <<<"$TRACE_ROWS" >/dev/null; then
     printf 'The trace rows did not pass verification.\n' >&2
     false
   fi &&
   jq --arg trace_id "$TRACE_ID" '{trace_id: $trace_id, verified_span_count: length}' <<<"$TRACE_ROWS"
   ```

Ожидаемая форма вывода (идентификаторы и количества различаются):

   ```text
   {"trace_id":"<trace-id>","verified_span_count":2}
   ```

## Проверка журналов доступа в Container Insights {#verify-access-logs-in-container-insights}

По умолчанию agentgateway записывает один структурированный журнал доступа для каждого запроса в stdout. Агент `ama-logs` собирает этот вывод для Container Insights независимо от OpenTelemetry Collector и DCR трассировок.

1. Определите рабочую область Log Analytics, связанную с Container Insights, и убедитесь в готовности агента сбора.

   {{< reuse "agw-docs/snippets/azure-monitor-container-insights-workspace.md" >}}

2. Запросите `ContainerLogV2` для типичного запроса, отправленного при проверке трассировки. Повторяйте весь блок до успеха или до истечения 15 минут.

   ```sh
   case "$HTTP_STATUS" in
     2??) ;;
     *) false ;;
   esac &&
   if ! jq -e '
     type == "array" and length > 0 and
     all(.[]; type == "string" and length > 0)' \
     <<<"$STANDALONE_PODS_JSON" >/dev/null; then
     printf 'No standalone pod names were found.\n' >&2
     false
   fi &&
   ACCESS_LOG_QUERY="$(jq -nr \
     --arg start "$ACCESS_LOG_START" \
     --arg namespace "$STANDALONE_NAMESPACE" \
     --argjson pods "$STANDALONE_PODS_JSON" \
     --arg status "$HTTP_STATUS" \
     --arg trace_id "$TRACE_ID" '
       "ContainerLogV2\n" +
       "| where TimeGenerated >= todatetime(\"" + $start + "\")\n" +
       "| where PodNamespace == \"" + $namespace + "\"\n" +
       "| where PodName in (" + ($pods | map(@json) | join(", ")) + ")\n" +
       "| where ContainerName == \"agentgateway\"\n" +
       "| extend LogFields = parse_json(tostring(LogMessage))\n" +
       "| where tostring(LogFields[\"http.status\"]) == \"" + $status + "\" or tostring(LogMessage) contains \"http.status=" + $status + "\"\n" +
       "| where tostring(LogFields[\"trace.id\"]) == \"" + $trace_id + "\" or tostring(LogMessage) contains \"trace.id=" + $trace_id + "\"\n" +
       "| where isnotnull(LogFields.duration) or tostring(LogMessage) contains \"duration=\"\n" +
       "| project TimeGenerated, PodName, ContainerName, LogMessage\n" +
       "| take 20"
     ')" &&
   ACCESS_LOG_ROWS="$(az monitor log-analytics query \
     --workspace "$CONTAINER_INSIGHTS_WORKSPACE_ID" \
     --analytics-query "$ACCESS_LOG_QUERY" \
     --timespan PT30M \
     --output json \
     --only-show-errors)" &&
   if ! jq -e \
     --argjson pods "$STANDALONE_PODS_JSON" \
     --arg status_code "$HTTP_STATUS" \
     --arg trace_id "$TRACE_ID" \
     --arg status "http.status=${HTTP_STATUS}" \
     --arg trace "trace.id=${TRACE_ID}" '
     def matches_request:
       (if (.LogMessage | type) == "object" then .LogMessage
        else (try (.LogMessage | fromjson) catch null) end) as $fields |
       if ($fields | type) == "object" then
         ($fields["http.status"] | tostring) == $status_code and
         $fields["trace.id"] == $trace_id and $fields.duration != null
       else
         (.LogMessage | contains($status)) and
         (.LogMessage | contains($trace)) and
         (.LogMessage | contains("duration="))
       end;
     length > 0 and
     all(.[];
       .PodName as $pod |
       ($pods | index($pod)) != null and
       .ContainerName == "agentgateway" and
       matches_request)
   ' <<<"$ACCESS_LOG_ROWS" >/dev/null; then
     printf 'The access log rows did not pass verification.\n' >&2
     false
   fi &&
   jq '{verified_access_log_rows: length}' <<<"$ACCESS_LOG_ROWS"
   ```

   Ожидаемая форма вывода (количества различаются):

   ```text
   {"verified_access_log_rows":1}
   ```

   Запрос выводит только количество проверенных строк и сохраняет тела журналов в `ACCESS_LOG_ROWS`. Просматривайте эту переменную только если политика журналирования разрешает доступ к метаданным запросов, записанным agentgateway.

## Очистка интеграции {#clean-up-the-integration}

Восстановите исходный релиз перед удалением назначения телеметрии. Сохраните неизменённые `HELM_VALUES_BACKUP` и `STANDALONE_CHART_VERSION` из настройки. Если оболочка настройки потеряна, пропустите следующий блок и откатитесь к выведенной при настройке ревизии: выполните `helm history "$STANDALONE_RELEASE" --namespace "$STANDALONE_NAMESPACE"` для проверки, затем `helm rollback "$STANDALONE_RELEASE" <revision> --namespace "$STANDALONE_NAMESPACE" --wait`. После этого удалите оставшиеся файлы `agentgateway-user-values.*` и `agentgateway-merged-values.*` из временного каталога. Не удаляйте релиз, его пространство имён или конфигурацию моделей. Восстановление резервной копии также восстанавливает исходные настройки метрик и трассировки. Наблюдаемость, настроенная до этого руководства, сохраняется.

```sh
[ -s "${HELM_VALUES_BACKUP:?Keep the original Helm values backup}" ] &&
if ! jq -e '.config | type == "object" and length > 0' "$HELM_VALUES_BACKUP" >/dev/null; then
  printf 'The values backup has no config mapping.\n' >&2
  false
fi &&
helm upgrade "$STANDALONE_RELEASE" "$STANDALONE_CHART" \
  --version "${STANDALONE_CHART_VERSION:?Keep the original chart version}" \
  --namespace "$STANDALONE_NAMESPACE" \
  --reset-values \
  --values "$HELM_VALUES_BACKUP" \
  --atomic --wait --timeout 5m &&
kubectl rollout status deployment/"$STANDALONE_DEPLOYMENT" \
  --namespace "$STANDALONE_NAMESPACE" --timeout=5m &&
printf '%s\n' 'Original standalone values restored.'
```

Ожидаемый итоговый вывод после успешных проверок:

```text
Original standalone values restored.
```

Повторите типичный запрос к модели и убедитесь в его успешности. Если восстановление или запрос завершится сбоем, остановитесь и сохраните резервную копию и коллектор для расследования. Не удаляйте коллектор, который ещё использует другая рабочая нагрузка.

Удалите только монитор автономного релиза, созданный этим руководством:

```sh
kubectl delete podmonitors.azmonitoring.coreos.com "$STANDALONE_POD_MONITOR" \
  --namespace "$STANDALONE_NAMESPACE" --ignore-not-found --wait=true &&
printf '%s\n' 'Guide standalone monitor removed.'
```

Ожидаемый итоговый вывод после успешных проверок:

```text
Guide standalone monitor removed.
```

{{< reuse "agw-docs/snippets/azure-monitor-cleanup.md" >}}

После успешного восстановления и очистки удалите файл объединённых значений:

```sh
rm -f -- "${HELM_MERGED_VALUES:?Keep the merged values path}" &&
printf '%s\n' 'Merged values file removed.'
```

Ожидаемый итоговый вывод после успешных проверок:

```text
Merged values file removed.
```

Резервная копия — открытая текстовая копия пользовательских значений Helm и может содержать учётные данные провайдеров. Удалите её, когда она больше не нужна для восстановления:

```sh
rm -f -- "${HELM_VALUES_BACKUP:?Keep the original values path}" &&
printf '%s\n' 'Values backup removed.'
```

Ожидаемый итоговый вывод после успешных проверок:

```text
Values backup removed.
```

## Устранение неполадок интеграции {#troubleshoot-the-integration}

Начните с признака проблемы для проверяемых метрик, журналов доступа или трассировок.

| Признак | Проверки |
| --- | --- |
| CRD `PodMonitor` отсутствует | Убедитесь, что управляемый Prometheus включён в AKS. Выполните `kubectl get crd podmonitors.azmonitoring.coreos.com`. |
| Цель метрик отсутствует | Сравните текущие метки пода со всеми тремя метками селектора `PodMonitor`. Проверьте метку экземпляра на основе релиза, именованный порт `metrics` и путь `/metrics`. |
| Цель сообщает `up = 0` | Проверьте готовность пода, именованный порт, `/metrics` и политики между управляемым сборщиком Azure и подом. |
| Счётчик запросов не растёт | Обновите список готовых подов, убедитесь, что запрос дошёл до одного из подов релиза после начала сбора монитором, и повторите суммарный запрос по пространству имён и подам через несколько интервалов сбора. |
| DaemonSet `ama-logs` отсутствует или недоступен | Убедитесь, что Container Insights включён на кластере AKS и его управляемое удостоверение может записывать в связанную рабочую область Log Analytics. |
| В `ContainerLogV2` нет записи журнала доступа | Убедитесь, что DCR Container Insights включает `Microsoft-ContainerLogV2`, сбор stdout включён, а запрос использует готовые поды выбранного релиза и пространства имён. Дайте до 15 минут на приём. |
| Значения Helm отсутствуют или неожиданны | Изучите `helm get values` без `--all`, неизменённую резервную копию и полученный JSON. Убедитесь, что объединение сохранило посторонние записи `extraEnv`, а обновление использовало `--reset-values`, а не `--reuse-values`. |
| Прокси не может обратиться к коллектору | Проверьте конечные точки Service ClusterIP, имя DNS, TCP-порт 4317, готовность коллектора и журналы прокси. |
| NetworkPolicy блокирует прокси | Убедитесь, что селектор пространства имён и все три метки пода соответствуют выбранному автономному релизу. Проверьте, что сетевой плагин кластера применяет NetworkPolicy. |
| Переменные Workload Identity отсутствуют | Проверьте OIDC и Workload Identity в AKS, метку пода `azure.workload.identity/use: "true"`, аннотацию идентификатора клиента сервисной учётной записи, issuer, аудиторию и точный федеративный субъект. После исправления метаданных перезапустите коллектор. |
| Экспорт коллектора сообщает `401` | Проверьте поля удостоверения рабочей нагрузки `azure_auth`, проецируемые переменные среды и область `https://monitor.azure.com/.default`. |
| Экспорт коллектора сообщает `403` | Убедитесь, что `Monitoring Metrics Publisher` назначен субъекту коллектора в точной области DCR. Дайте время на распространение роли. |
| Нативная конечная точка отклоняется | Убедитесь, что она использует `logsIngestion.endpoint` DCE без завершающей косой черты, за которым следуют неизменяемый идентификатор DCR и путь нативного потока трассировок. |
| Коллектор экспортирует, но `OTelSpans` пуст | Убедитесь, что и прямой источник данных, и поток данных содержат все три потока спанов, событий и ресурсов и направлены в нужную рабочую область. |
| Известный идентификатор трассировки ещё не виден | Запросите 30-минутное окно и дайте до 15 минут на нативный приём. Убедитесь, что типичный запрос вернул 2xx. |
| Блок значений завершился сбоем или `helm upgrade` откатился | Релиз сохраняет исходные значения. Проверьте это с `helm history`, удалите файлы из `HELM_VALUES_BACKUP` и `HELM_MERGED_VALUES`, выполните `unset HELM_VALUES_BACKUP HELM_MERGED_VALUES` и повторите блок значений. |
