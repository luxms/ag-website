Коллектор аутентифицируется как назначенное пользователем управляемое удостоверение. AKS проецирует подписанный токен сервисной учётной записи в под коллектора, поэтому для этого варианта не нужны секрет клиента, строка подключения, ключ инструментирования или ресурс Application Insights.

1. Создайте и проверьте удостоверение коллектора, затем запишите идентификаторы клиента и субъекта.

   ```sh
   if [ "${AZURE_NAME_PREFLIGHT_PASSED:-false}" != "true" ]; then
     printf 'Run the Azure resource-name checks in this shell first.\n' >&2
     false
   fi &&
   az identity create \
     --subscription "$SUBSCRIPTION_ID" \
     --resource-group "$RESOURCE_GROUP" \
     --name "$COLLECTOR_IDENTITY" \
     --location "$LOCATION" \
     --output none \
     --only-show-errors &&
   identity_json="$(az identity show \
     --subscription "$SUBSCRIPTION_ID" \
     --resource-group "$RESOURCE_GROUP" \
     --name "$COLLECTOR_IDENTITY" \
     --output json \
     --only-show-errors)" &&
   if ! jq -e \
     '
       ((.id // "") | length > 0) and
       (.clientId | test("^[0-9A-Fa-f-]{36}$")) and
       (.principalId | test("^[0-9A-Fa-f-]{36}$"))' \
     <<<"$identity_json" >/dev/null; then
     printf 'The new Collector identity failed validation.\n' >&2
     false
   fi &&
   COLLECTOR_CLIENT_ID="$(jq -er '.clientId | select(length > 0)' \
     <<<"$identity_json")" &&
   COLLECTOR_PRINCIPAL_ID="$(jq -er '.principalId | select(length > 0)' \
     <<<"$identity_json")" &&
   export COLLECTOR_CLIENT_ID COLLECTOR_PRINCIPAL_ID &&
   export GUIDE_CREATED_COLLECTOR_ID="$(jq -er '.id' <<<"$identity_json")" &&
   printf '%s\n' 'Collector identity validated.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Collector identity validated.
   ```

2. Получите issuer OIDC AKS и создайте федеративные учётные данные удостоверения для точного субъекта сервисной учётной записи коллектора.

   ```sh
   aks_json="$(az aks show \
     --subscription "$SUBSCRIPTION_ID" \
     --resource-group "$RESOURCE_GROUP" \
     --name "$AKS_CLUSTER" \
     --output json \
     --only-show-errors)" &&
   if ! jq -e '
     .oidcIssuerProfile.enabled == true and
     .securityProfile.workloadIdentity.enabled == true and
     (.oidcIssuerProfile.issuerUrl // "") != ""' \
     <<<"$aks_json" >/dev/null; then
     printf 'AKS OIDC or Workload Identity is not enabled.\n' >&2
     false
   fi &&
   AKS_OIDC_ISSUER="$(jq -er '.oidcIssuerProfile.issuerUrl' \
     <<<"$aks_json")" &&
   export AKS_OIDC_ISSUER &&
   export COLLECTOR_SUBJECT="system:serviceaccount:${OTEL_NAMESPACE}:${OTEL_SERVICE_ACCOUNT}" &&
   credentials="$(az identity federated-credential list \
     --subscription "$SUBSCRIPTION_ID" \
     --resource-group "$RESOURCE_GROUP" \
     --identity-name "$COLLECTOR_IDENTITY" \
     --output json \
     --only-show-errors)" &&
   if ! jq -e --arg name "$FEDERATED_CREDENTIAL_NAME" '[.[] | select(.name == $name)] | length == 0' \
     <<<"$credentials" >/dev/null; then
     printf 'Refusing an existing federated credential named %s.\n' \
       "$FEDERATED_CREDENTIAL_NAME" >&2
     false
   fi &&
   az identity federated-credential create \
     --subscription "$SUBSCRIPTION_ID" \
     --resource-group "$RESOURCE_GROUP" \
     --identity-name "$COLLECTOR_IDENTITY" \
     --name "$FEDERATED_CREDENTIAL_NAME" \
     --issuer "$AKS_OIDC_ISSUER" \
     --subject "$COLLECTOR_SUBJECT" \
     --audiences api://AzureADTokenExchange \
     --output none \
     --only-show-errors &&
   printf '%s\n' 'Collector federation created.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Collector federation created.
   ```

3. Назначьте `Monitoring Metrics Publisher` в области DCR. Несмотря на название, эта роль также разрешает запись нативных трассировок OTLP в DCR. Команды сохраняют существующее подходящее назначение и создают новое только при его отсутствии. Повторный запуск сохраняет запись о создании в рамках этого руководства; существовавшее ранее назначение не записывается, поэтому очистка оставляет его на месте.

   ```sh
   MONITORING_METRICS_PUBLISHER_ROLE_ID="3913510d-42f4-4e42-8a64-420c390055eb" &&
   assignments="$(az role assignment list \
     --subscription "$SUBSCRIPTION_ID" \
     --assignee-object-id "$COLLECTOR_PRINCIPAL_ID" \
     --role "$MONITORING_METRICS_PUBLISHER_ROLE_ID" \
     --scope "$DATA_COLLECTION_RULE_ID" \
     --output json --only-show-errors)" &&
   if ! jq -e \
     --arg principal "$COLLECTOR_PRINCIPAL_ID" \
     --arg scope "$DATA_COLLECTION_RULE_ID" \
     --arg role "$MONITORING_METRICS_PUBLISHER_ROLE_ID" '
       type == "array" and length <= 1 and
       all(.[];
         (.principalId | ascii_downcase) == ($principal | ascii_downcase) and
         (.scope | ascii_downcase) == ($scope | ascii_downcase) and
         (.roleDefinitionId | ascii_downcase | endswith("/" + ($role | ascii_downcase))))' \
     <<<"$assignments" >/dev/null; then
     printf 'The Collector has unexpected Monitoring Metrics Publisher assignments at the DCR scope.\n' >&2
     false
   fi &&
   if [ "$(jq 'length' <<<"$assignments")" -eq 0 ]; then
     GUIDE_CREATED_ROLE_ASSIGNMENT_ID="$(az role assignment create \
       --subscription "$SUBSCRIPTION_ID" \
       --assignee-object-id "$COLLECTOR_PRINCIPAL_ID" \
       --assignee-principal-type ServicePrincipal \
       --role "$MONITORING_METRICS_PUBLISHER_ROLE_ID" \
       --scope "$DATA_COLLECTION_RULE_ID" \
       --query id --output tsv --only-show-errors)" &&
     [ -n "$GUIDE_CREATED_ROLE_ASSIGNMENT_ID" ] &&
     export GUIDE_CREATED_ROLE_ASSIGNMENT_ID
   elif [ "${GUIDE_CREATED_ROLE_ASSIGNMENT_ID:-}" != "$(jq -r '.[0].id' <<<"$assignments")" ]; then
     unset GUIDE_CREATED_ROLE_ASSIGNMENT_ID
   fi &&
   printf '%s\n' 'Collector DCR publish permission verified.'
   ```

   Ожидаемый итоговый вывод после успешных проверок:

   ```text
   Collector DCR publish permission verified.
   ```
