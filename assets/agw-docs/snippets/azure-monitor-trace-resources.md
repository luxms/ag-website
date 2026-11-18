Microsoft рекомендует [ресурс Application Insights с поддержкой OTLP](https://learn.microsoft.com/azure/azure-monitor/containers/opentelemetry-protocol-ingestion), который создаёт DCE и DCR вместе с конечными точками для журналов и метрик. Это руководство вместо этого напрямую создаёт DCE и DCR только для трассировок. Метрики и журналы доступа уже поступают в Azure Monitor через управляемый Prometheus и Container Insights, поэтому коллектор отправляет только трассировки.

В примере используется публичный DCE, чтобы настроить трассировку без предварительной настройки частных конечных точек и их DNS. Коллектор аутентифицируется через AKS Workload Identity. Трассировки передаются по HTTPS.

Если нужен частный приём данных, см. [рекомендации по проектированию Azure Monitor Private Link](https://learn.microsoft.com/azure/azure-monitor/fundamentals/private-link-design) для настройки Azure Monitor Private Link Scope (AMPLS), частной конечной точки и DNS.

DCR отправляет в Log Analytics только следующие три нативных потока трассировок OpenTelemetry.

| Поток | Содержимое |
| --- | --- |
| `Microsoft-OTel-Traces-Spans` | Операции внутри трассировки с временными характеристиками, статусом и атрибутами. |
| `Microsoft-OTel-Traces-Events` | События спанов, включая записанные исключения. |
| `Microsoft-OTel-Traces-Resources` | Атрибуты источника телеметрии, например имя сервиса и экземпляр. |

1. Выполните следующие проверки только для чтения на конфликты с существующими ресурсами Azure и восстанавливаемыми рабочими областями Log Analytics. Перед продолжением устраните любые ошибки API или разрешений. Выполните проверки один раз перед созданием ресурсов; если последующий шаг завершится сбоем, исправьте причину и повторите только этот шаг в той же оболочке. Новая оболочка теряет результат проверки и записи о создании. В этом случае продолжайте только после подтверждения, что существующие ресурсы созданы этим руководством, затем выполните `export AZURE_NAME_PREFLIGHT_PASSED=true`. Очистка по руководству не удаляет ресурсы, создание которых не зафиксировано, поэтому удалите их командой `az resource delete --ids`, когда они не будут использоваться ни одной рабочей нагрузкой.

   ```sh
   unset AZURE_NAME_PREFLIGHT_PASSED
   azure_resources="$(az resource list \
     --subscription "$SUBSCRIPTION_ID" \
     --resource-group "$RESOURCE_GROUP" \
     --output json --only-show-errors)" &&
   if ! jq -e \
     --arg workspace "$LOG_ANALYTICS_WORKSPACE" \
     --arg dce "$DATA_COLLECTION_ENDPOINT" \
     --arg dcr "$DATA_COLLECTION_RULE" \
     --arg identity "$COLLECTOR_IDENTITY" '
       type == "array" and
       all(.[];
         ((.type | ascii_downcase) != "microsoft.operationalinsights/workspaces" or
           (.name | ascii_downcase) != ($workspace | ascii_downcase)) and
         ((.type | ascii_downcase) != "microsoft.insights/datacollectionendpoints" or
           (.name | ascii_downcase) != ($dce | ascii_downcase)) and
         ((.type | ascii_downcase) != "microsoft.insights/datacollectionrules" or
           (.name | ascii_downcase) != ($dcr | ascii_downcase)) and
         ((.type | ascii_downcase) != "microsoft.managedidentity/userassignedidentities" or
           (.name | ascii_downcase) != ($identity | ascii_downcase)))' \
     <<<"$azure_resources" >/dev/null; then
     printf 'An Azure resource with a configured name already exists.\n' >&2
     false
   fi &&
   deleted_workspaces="$(az monitor log-analytics workspace list-deleted-workspaces \
     --subscription "$SUBSCRIPTION_ID" \
     --resource-group "$RESOURCE_GROUP" \
     --output json --only-show-errors)" &&
   if ! jq -e --arg name "$LOG_ANALYTICS_WORKSPACE" --arg location "$LOCATION" '
     type == "array" and
     all(.[];
       ((.name // "") | ascii_downcase) != ($name | ascii_downcase) or
       ((.location // "") | ascii_downcase) != ($location | ascii_downcase))' \
     <<<"$deleted_workspaces" >/dev/null; then
     printf 'A recoverable deleted Log Analytics workspace uses this name and location.\n' >&2
     false
   fi &&
   export AZURE_NAME_PREFLIGHT_PASSED=true &&
   printf '%s\n' 'Azure resource-name checks passed.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Azure resource-name checks passed.
   ```

2. Создайте и проверьте рабочую область Log Analytics, затем получите её идентификатор ресурса и идентификатор рабочей области.

   ```sh
   if [ "${AZURE_NAME_PREFLIGHT_PASSED:-false}" != "true" ]; then
     printf 'Run the Azure resource-name checks in this shell first.\n' >&2
     false
   fi &&
   az monitor log-analytics workspace create \
     --subscription "$SUBSCRIPTION_ID" \
     --resource-group "$RESOURCE_GROUP" \
     --workspace-name "$LOG_ANALYTICS_WORKSPACE" \
     --location "$LOCATION" \
     --sku PerGB2018 \
     --retention-time 30 \
     --output none \
     --only-show-errors &&
   workspace_json="$(az monitor log-analytics workspace show \
     --subscription "$SUBSCRIPTION_ID" \
     --resource-group "$RESOURCE_GROUP" \
     --workspace-name "$LOG_ANALYTICS_WORKSPACE" \
     --output json \
     --only-show-errors)" &&
   if ! jq -e \
     --arg location "$LOCATION" '
       (.location | ascii_downcase) == ($location | ascii_downcase) and
       .provisioningState == "Succeeded" and
       .sku.name == "PerGB2018" and
       (.customerId // "") != ""' \
     <<<"$workspace_json" >/dev/null; then
     printf 'The new Log Analytics workspace failed validation.\n' >&2
     false
   fi &&
   LOG_ANALYTICS_RESOURCE_ID="$(jq -er '.id | select(length > 0)' \
     <<<"$workspace_json")" &&
   LOG_ANALYTICS_WORKSPACE_ID="$(jq -er '.customerId | select(length > 0)' \
     <<<"$workspace_json")" &&
   export LOG_ANALYTICS_RESOURCE_ID LOG_ANALYTICS_WORKSPACE_ID &&
   export GUIDE_CREATED_WORKSPACE_ID="$LOG_ANALYTICS_RESOURCE_ID" &&
   printf '%s\n' 'Log Analytics workspace validated.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Log Analytics workspace validated.
   ```

3. Создайте публичный DCE с версией API Azure Monitor `2024-03-11`, затем получите и проверьте ресурс.

   ```sh
   export DATA_COLLECTION_ENDPOINT_ID="/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.Insights/dataCollectionEndpoints/${DATA_COLLECTION_ENDPOINT}" &&
   DCE_BODY="$(jq -n \
     --arg location "$LOCATION" '{
       location: $location,
       properties: {
         description: "agentgateway native OTLP endpoint",
         networkAcls: {publicNetworkAccess: "Enabled"}
       }
     }')" &&
   export DCE_BODY &&
   az rest \
     --method put \
     --url "${DATA_COLLECTION_ENDPOINT_ID}?api-version=2024-03-11" \
     --body "$DCE_BODY" \
     --output none \
     --only-show-errors &&
   DCE_JSON="$(az rest \
     --method get \
     --url "${DATA_COLLECTION_ENDPOINT_ID}?api-version=2024-03-11" \
     --output json \
     --only-show-errors)" &&
   export DCE_JSON &&
   if ! jq -e \
     --arg name "$DATA_COLLECTION_ENDPOINT" \
     --arg location "$LOCATION" '
       .name == $name and
       (.location | ascii_downcase) == ($location | ascii_downcase) and
       .properties.provisioningState == "Succeeded" and
       .properties.networkAcls.publicNetworkAccess == "Enabled" and
       (.properties.logsIngestion.endpoint | test("^https://"))' \
     <<<"$DCE_JSON" >/dev/null; then
     printf 'The new Data Collection Endpoint failed validation.\n' >&2
     false
   fi &&
   export GUIDE_CREATED_DCE_ID="$DATA_COLLECTION_ENDPOINT_ID" &&
   printf '%s\n' 'Data Collection Endpoint validated.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Data Collection Endpoint validated.
   ```

   | Поле | Описание |
   | --- | --- |
   | `location` | Размещает DCE в выбранном регионе Azure. |
   | `properties.provisioningState` | Перед использованием конечной точки приёма должно сообщать `Succeeded`. |
   | `properties.networkAcls.publicNetworkAccess` | Позволяет коллектору обращаться к DCE через публичную конечную точку. Если кластер блокирует публичный исходящий трафик, используйте схему частного подключения. |
   | `properties.logsIngestion.endpoint` | Предоставляет префикс конечной точки, возвращённый Azure. Команда удаляет завершающую косую черту перед добавлением неизменяемого пути DCR. |

4. Создайте DCR только для трассировок с версией API Azure Monitor `2024-03-11`, затем получите и проверьте ресурс.

   ```sh
   export DATA_COLLECTION_RULE_ID="/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.Insights/dataCollectionRules/${DATA_COLLECTION_RULE}" &&
   DCR_BODY="$(jq -n \
     --arg location "$LOCATION" \
     --arg dce "$DATA_COLLECTION_ENDPOINT_ID" \
     --arg workspace "$LOG_ANALYTICS_RESOURCE_ID" '
     def trace_streams: [
       "Microsoft-OTel-Traces-Spans",
       "Microsoft-OTel-Traces-Events",
       "Microsoft-OTel-Traces-Resources"
     ];
     {
       location: $location,
       properties: {
         description: "agentgateway native OTLP traces",
         dataCollectionEndpointId: $dce,
         directDataSources: {
           otelTraces: [{
             streams: trace_streams,
             enrichWithResourceAttributes: ["*"],
             name: "otelTracesDataSourceDirect"
           }]
         },
         destinations: {
           logAnalytics: [{
             workspaceResourceId: $workspace,
             name: "otelLaw"
           }]
         },
         dataFlows: [{
           streams: trace_streams,
           destinations: ["otelLaw"]
         }]
       }
     }')" &&
   export DCR_BODY &&
   az rest \
     --method put \
     --url "${DATA_COLLECTION_RULE_ID}?api-version=2024-03-11" \
     --body "$DCR_BODY" \
     --output none \
     --only-show-errors &&
   DCR_JSON="$(az rest \
     --method get \
     --url "${DATA_COLLECTION_RULE_ID}?api-version=2024-03-11" \
     --output json \
     --only-show-errors)" &&
   export DCR_JSON &&
   if ! jq -e \
     --arg name "$DATA_COLLECTION_RULE" \
     --arg location "$LOCATION" \
     --arg dce "$DATA_COLLECTION_ENDPOINT_ID" \
     --arg workspace "$LOG_ANALYTICS_RESOURCE_ID" '
       def expected: [
         "Microsoft-OTel-Traces-Events",
         "Microsoft-OTel-Traces-Resources",
         "Microsoft-OTel-Traces-Spans"
       ];
       .name == $name and
       (.location | ascii_downcase) == ($location | ascii_downcase) and
       .properties.provisioningState == "Succeeded" and
       (.properties.dataCollectionEndpointId | ascii_downcase) == ($dce | ascii_downcase) and
       (.properties.dataSources // {}) == {} and
       (.properties.references // {}) == {} and
       (.properties.directDataSources | keys) == ["otelTraces"] and
       (.properties.directDataSources.otelTraces | length) == 1 and
       (.properties.directDataSources.otelTraces[0].streams | sort) == expected and
       .properties.directDataSources.otelTraces[0].enrichWithResourceAttributes == ["*"] and
       (.properties.destinations | keys) == ["logAnalytics"] and
       (.properties.destinations.logAnalytics | length) == 1 and
       (.properties.destinations.logAnalytics[0] | {workspaceResourceId, name}) == {
         workspaceResourceId: $workspace, name: "otelLaw"
       } and
       (.properties.dataFlows | length) == 1 and
       (.properties.dataFlows[0].streams | sort) == expected and
       .properties.dataFlows[0].destinations == ["otelLaw"] and
       (.properties.immutableId // "") != ""' \
     <<<"$DCR_JSON" >/dev/null; then
     printf 'The new Data Collection Rule failed trace-only validation.\n' >&2
     false
   fi &&
   export GUIDE_CREATED_DCR_ID="$DATA_COLLECTION_RULE_ID" &&
   printf '%s\n' 'Trace-only Data Collection Rule validated.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Trace-only Data Collection Rule validated.
   ```

   | Поле | Описание |
   | --- | --- |
   | `properties.dataCollectionEndpointId` | Связывает эту DCR с DCE, созданным на предыдущем шаге. |
   | `properties.directDataSources.otelTraces[].streams` | Принимает нативные потоки спанов, событий и ресурсов. Правило не содержит источников метрик или журналов. |
   | `properties.directDataSources.otelTraces[].enrichWithResourceAttributes` | Копирует атрибуты ресурсов OpenTelemetry, включая удостоверение сервиса, в нативные таблицы. |
   | `properties.destinations.logAnalytics` | Выбирает рабочую область Log Analytics, хранящую записи трассировок. |
   | `properties.dataFlows` | Отправляет все три потока трассировок в назначение `otelLaw`. |
   | `properties.immutableId` | Формирует неизменяемый сегмент правила в нативном URL приёма. |

5. Сформируйте и проверьте нативную конечную точку трассировок коллектора из конечной точки приёма журналов DCE и неизменяемого идентификатора DCR.

   ```sh
   DCE_LOGS_INGESTION_ENDPOINT="$(jq -er \
     '.properties.logsIngestion.endpoint | select(length > 0)' \
     <<<"$DCE_JSON")" &&
   DCR_IMMUTABLE_ID="$(jq -er \
     '.properties.immutableId | select(length > 0)' \
     <<<"$DCR_JSON")" &&
   AZURE_MONITOR_OTLP_TRACES_ENDPOINT="${DCE_LOGS_INGESTION_ENDPOINT%/}/dataCollectionRules/${DCR_IMMUTABLE_ID}/streams/Microsoft-OTLP-Traces/otlp/v1/traces" &&
   if ! jq -en --arg endpoint "$AZURE_MONITOR_OTLP_TRACES_ENDPOINT" '$endpoint | test("^https://[^|&\\\\[:space:]]+$")' >/dev/null; then
     printf 'The OTLP traces endpoint is invalid.\n' >&2
     false
   fi &&
   export DCE_LOGS_INGESTION_ENDPOINT DCR_IMMUTABLE_ID &&
   export AZURE_MONITOR_OTLP_TRACES_ENDPOINT &&
   printf '%s\n' 'Native OTLP traces endpoint configured.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Native OTLP traces endpoint configured.
   ```
