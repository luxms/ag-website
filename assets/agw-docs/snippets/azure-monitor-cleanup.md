Следующие команды удаляют указанные объекты коллектора, но не их пространство имён. Выполняйте их только после восстановления или удаления конфигурации трассировки выше и подтверждения, что никакая другая рабочая нагрузка не использует этот коллектор. Используйте те же переменные и незанятые имена ресурсов, которые прошли проверки настройки. Для очистки нужно разрешение Kubernetes на удаление этих объектов.

```sh
kubectl delete deployment "$OTEL_COLLECTOR_NAME" \
  --namespace "$OTEL_NAMESPACE" --ignore-not-found --wait=true &&
kubectl delete service "$OTEL_COLLECTOR_NAME" \
  --namespace "$OTEL_NAMESPACE" --ignore-not-found --wait=true &&
kubectl delete configmap "$OTEL_COLLECTOR_NAME" \
  --namespace "$OTEL_NAMESPACE" --ignore-not-found --wait=true &&
kubectl delete serviceaccount "$OTEL_SERVICE_ACCOUNT" \
  --namespace "$OTEL_NAMESPACE" --ignore-not-found --wait=true &&
kubectl delete networkpolicy "$OTEL_NETWORK_POLICY" \
  --namespace "$OTEL_NAMESPACE" --ignore-not-found --wait=true &&
printf '%s\n' 'Collector objects removed.'
```

Ожидаемый итоговый вывод после успешных проверок:

```text
Collector objects removed.
```

Убедитесь, что коллектор и его сервисная учётная запись отсутствуют:

```sh
deployment_state="$(kubectl get deployment "$OTEL_COLLECTOR_NAME" \
  --namespace "$OTEL_NAMESPACE" --ignore-not-found --output name)" &&
if [ -n "$deployment_state" ]; then
  printf 'The Collector Deployment still exists: %s.\n' "$deployment_state" >&2
  false
fi &&
service_account_state="$(kubectl get serviceaccount "$OTEL_SERVICE_ACCOUNT" \
  --namespace "$OTEL_NAMESPACE" --ignore-not-found --output name)" &&
if [ -n "$service_account_state" ]; then
  printf 'The Collector ServiceAccount still exists: %s.\n' "$service_account_state" >&2
  false
fi &&
printf '%s\n' 'Collector deployment and ServiceAccount are absent.'
```

Ожидаемый итоговый вывод после успешных проверок:

```text
Collector deployment and ServiceAccount are absent.
```

Ресурсы Azure можно оставить для следующей проверки. За хранение или приём данных может продолжать начисляться плата. Если вы сохраняете удостоверение, но удаляете федерацию этого кластера, сначала проверьте её субъект, аудиторию и issuer. Пример удаляет только конкретные учётные данные, созданные этим руководством, а не управляемое удостоверение:

```sh
credential_json="$(az identity federated-credential show \
  --subscription "$SUBSCRIPTION_ID" --resource-group "$RESOURCE_GROUP" \
  --identity-name "$COLLECTOR_IDENTITY" --name "$FEDERATED_CREDENTIAL_NAME" \
  --output json --only-show-errors)" &&
if ! jq -e --arg subject "$COLLECTOR_SUBJECT" --arg issuer "$AKS_OIDC_ISSUER" '
  .subject == $subject and .issuer == $issuer and
  .audiences == ["api://AzureADTokenExchange"]' <<<"$credential_json" >/dev/null; then
  printf 'The federated credential does not match the expected subject, issuer, and audience.\n' >&2
  false
fi &&
az identity federated-credential delete \
  --subscription "$SUBSCRIPTION_ID" --resource-group "$RESOURCE_GROUP" \
  --identity-name "$COLLECTOR_IDENTITY" --name "$FEDERATED_CREDENTIAL_NAME" \
  --yes --output none --only-show-errors &&
printf '%s\n' 'Collector federation removed.'
```

Ожидаемый итоговый вывод после успешных проверок:

```text
Collector federation removed.
```

Если ресурсы Azure, созданные руководством, не нужны ни одной рабочей нагрузке, их тоже можно удалить. Настройка фиксирует успешное создание в переменных `GUIDE_CREATED_*`. Сохраните значения из сессии настройки и не восстанавливайте их по именам ресурсов. Ранее в той же оболочке выполните проверку журналов доступа: она определяет рабочую область Container Insights.

Следующий блок отказывается выполнять удаление в таких случаях:

- В оболочке нет записи, что ресурс создан руководством.
- Руководство использовало существующее назначение роли, а не создало новое.
- Container Insights отправляет журналы в рабочую область руководства.
- Другая DCR в подписке всё ещё отправляет данные в рабочую область.
- Удостоверение коллектора всё ещё имеет федеративные учётные данные.

Оставьте такие ресурсы и права на месте для проверки их владельцем. Не удаляйте общее удостоверение или ресурсы, существовавшие до этого руководства. Сначала экспортируйте нужную телеметрию. Блок попросит ввести имя DCR, затем имя рабочей области. Удаление рабочей области удаляет хранящуюся в ней телеметрию, поэтому перед подтверждением проверьте идентификаторы ресурсов. Если блок остановится на середине, перед повтором проверьте оставшиеся ресурсы. Повторный запуск остановится на первом уже удалённом ресурсе. Эти команды требуют разрешений Azure на удаление и `Microsoft.Authorization/roleAssignments/delete` в области DCR. Они не удаляют кластер AKS или группу ресурсов.

```sh
expected_dcr="/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.Insights/dataCollectionRules/${DATA_COLLECTION_RULE}" &&
expected_dce="/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.Insights/dataCollectionEndpoints/${DATA_COLLECTION_ENDPOINT}" &&
expected_workspace="/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.OperationalInsights/workspaces/${LOG_ANALYTICS_WORKSPACE}" &&
if ! {
  [ "$DATA_COLLECTION_RULE_ID" = "$expected_dcr" ] &&
  [ "$DATA_COLLECTION_ENDPOINT_ID" = "$expected_dce" ] &&
  [ "$LOG_ANALYTICS_RESOURCE_ID" = "$expected_workspace" ] &&
  [ "${GUIDE_CREATED_DCR_ID:-}" = "$expected_dcr" ] &&
  [ "${GUIDE_CREATED_DCE_ID:-}" = "$expected_dce" ] &&
  [ "${GUIDE_CREATED_WORKSPACE_ID:-}" = "$expected_workspace" ] &&
  jq -en \
    --arg created "${GUIDE_CREATED_COLLECTOR_ID:-}" \
    --arg expected "/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.ManagedIdentity/userAssignedIdentities/${COLLECTOR_IDENTITY}" \
    --arg assignment "${GUIDE_CREATED_ROLE_ASSIGNMENT_ID:-}" \
    --arg assignment_prefix "${expected_dcr}/providers/Microsoft.Authorization/roleAssignments/" \
    --arg workspace "$expected_workspace" \
    --arg container_insights "${CONTAINER_INSIGHTS_WORKSPACE_RESOURCE_ID:-}" '
      ($created | ascii_downcase) == ($expected | ascii_downcase) and
      ($assignment | ascii_downcase | startswith($assignment_prefix | ascii_downcase)) and
      ($assignment | length) > ($assignment_prefix | length) and
      ($container_insights | length) > 0 and
      ($container_insights | ascii_downcase) != ($workspace | ascii_downcase)' >/dev/null
}; then
  printf 'Removal refused: this shell has no record that the guide created every resource, the role assignment was reused, or Container Insights uses the workspace.\n' >&2
  false
fi &&
subscription_dcrs='[]' &&
dcr_url="/subscriptions/${SUBSCRIPTION_ID}/providers/Microsoft.Insights/dataCollectionRules?api-version=2024-03-11" &&
while [ -n "$dcr_url" ]; do
  if dcr_page="$(az rest --method get --url "$dcr_url" --output json --only-show-errors)" &&
    subscription_dcrs="$(jq -c --argjson page "$dcr_page" '. + $page.value' <<<"$subscription_dcrs")"; then
    dcr_url="$(jq -r '.nextLink // empty' <<<"$dcr_page")"
  else
    dcr_url=""
    subscription_dcrs=""
  fi
done &&
if ! jq -e --arg own "$expected_dcr" --arg workspace "$expected_workspace" '
  type == "array" and
  all(.[];
    (.id | ascii_downcase) == ($own | ascii_downcase) or
    ([.properties.destinations.logAnalytics[]?.workspaceResourceId | ascii_downcase] |
      index($workspace | ascii_downcase)) == null)' \
  <<<"$subscription_dcrs" >/dev/null; then
  printf 'Removal refused: the subscription DCR listing failed, or another Data Collection Rule sends data to the workspace.\n' >&2
  false
fi &&
identity_credentials="$(az identity federated-credential list \
  --subscription "$SUBSCRIPTION_ID" --resource-group "$RESOURCE_GROUP" \
  --identity-name "$COLLECTOR_IDENTITY" --output json --only-show-errors)" &&
if ! jq -e 'type == "array" and length == 0' <<<"$identity_credentials" >/dev/null; then
  printf 'Removal refused: the Collector identity still has federated credentials that another workload may use.\n' >&2
  false
fi &&
printf 'Guide-created resources: %s\n%s\n%s\nIdentity: %s\n' \
  "$expected_dcr" "$expected_dce" "$expected_workspace" "$COLLECTOR_IDENTITY" &&
printf 'Type the Data Collection Rule name to confirm removal: ' &&
read -r cleanup_confirmation &&
[ "$cleanup_confirmation" = "$DATA_COLLECTION_RULE" ] &&
printf 'Type the Log Analytics workspace name to confirm deleting it and its stored telemetry: ' &&
read -r workspace_confirmation &&
[ "$workspace_confirmation" = "$LOG_ANALYTICS_WORKSPACE" ] &&
az role assignment delete \
  --subscription "$SUBSCRIPTION_ID" --ids "$GUIDE_CREATED_ROLE_ASSIGNMENT_ID" \
  --only-show-errors &&
az resource delete --subscription "$SUBSCRIPTION_ID" \
  --ids "$expected_dcr" "$expected_dce" --output none --only-show-errors &&
az identity delete --subscription "$SUBSCRIPTION_ID" \
  --resource-group "$RESOURCE_GROUP" --name "$COLLECTOR_IDENTITY" \
  --output none --only-show-errors &&
az monitor log-analytics workspace delete \
  --subscription "$SUBSCRIPTION_ID" --resource-group "$RESOURCE_GROUP" \
  --workspace-name "$LOG_ANALYTICS_WORKSPACE" --yes \
  --output none --only-show-errors &&
printf '%s\n' 'Guide-created Azure resources removed.'
```

Ожидаемый итоговый вывод после успешных проверок:

```text
Guide-created Azure resources removed.
```

После этого проверьте состав группы ресурсов и убедитесь, что удалены только нужные ресурсы. Удаление Log Analytics — мягкое удаление. Оно не очищает сохранённую телеметрию немедленно, а рабочая область с этим именем может оставаться доступной для восстановления. Не используйте `--force` только ради повторного использования имени. Восстановите рабочую область по документированной процедуре Azure или выберите незанятые имена для нового запуска. Если вместо этого вы сохраняете ресурсы, создайте заново точную федерацию для текущего issuer OIDC следующего кластера и разверните коллектор перед восстановлением экспорта трассировок.
