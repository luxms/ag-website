Зарегистрируйте Keycloak как провайдер удостоверений в пуле рабочих нагрузок Google Cloud и предоставьте его пользователю доступ к бакету Cloud Storage.

1. Задайте переменные окружения для проекта Google Cloud и создаваемых ресурсов. Имена бакетов глобально уникальны, поэтому имя включает идентификатор проекта.

   ```sh
   export PROJECT_ID=<your-project-id>
   export PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format="value(projectNumber)")
   export POOL_ID=agentgateway-pool
   export PROVIDER_ID=keycloak
   export BUCKET=agentgateway-te-$PROJECT_ID
   ```

2. Включите API, используемые Workload Identity Federation и Cloud Storage.

   ```sh
   gcloud services enable iam.googleapis.com sts.googleapis.com storage.googleapis.com \
     --project $PROJECT_ID
   ```

3. Создайте пул удостоверений рабочих нагрузок.

   ```sh
   gcloud iam workload-identity-pools create $POOL_ID \
     --project $PROJECT_ID \
     --location global \
     --display-name "agentgateway token exchange"
   ```

4. Создайте в пуле провайдер OIDC для области Keycloak.

   ```sh
   gcloud iam workload-identity-pools providers create-oidc $PROVIDER_ID \
     --project $PROJECT_ID \
     --location global \
     --workload-identity-pool $POOL_ID \
     --issuer-uri "https://keycloak.example.com/realms/agentgateway" \
     --allowed-audiences agentgateway \
     --attribute-mapping "google.subject=assertion.sub" \
     --jwk-json-path jwks.json
   ```

   | Настройка | Описание |
   | -- | -- |
   | `--issuer-uri` | Должно точно совпадать с утверждением `iss` входящего токена. Google требует издателя с `https://`. |
   | `--allowed-audiences` | Значения `aud`, принимаемые Google во входящем токене. Демонстрационная область задаёт `aud` как `agentgateway`. Если флаг опущен, `aud` токена должно быть полным именем ресурса провайдера: `https://iam.googleapis.com/projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/$POOL_ID/providers/$PROVIDER_ID`. |
   | `--attribute-mapping` | Сопоставляет утверждение `sub` токена с субъектом Google. Политики IAM ссылаются на федеративного пользователя по этому значению. |
   | `--jwk-json-path` | Загружает сохранённые ранее ключи подписи, чтобы Google проверял токены без обращения к издателю. Для IdP с общедоступной конечной точкой обнаружения `https://` опустите флаг: Google получит ключи самостоятельно. |

5. Создайте бакет с демонстрационным объектом.

   ```sh
   gcloud storage buckets create gs://$BUCKET --project $PROJECT_ID --location us-central1
   echo "hello from agentgateway" > hello.txt
   gcloud storage cp hello.txt gs://$BUCKET/hello.txt
   ```

6. Предоставьте пользователю Keycloak доступ на чтение бакета. Участник — федеративное удостоверение `testuser`: пул рабочих нагрузок и сохранённое ранее утверждение `sub`. Используйте номер проекта, а не идентификатор.

   ```sh
   gcloud storage buckets add-iam-policy-binding gs://$BUCKET \
     --member "principal://iam.googleapis.com/projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/$POOL_ID/subject/$USER_SUB" \
     --role roles/storage.objectViewer
   ```

   Изменения IAM могут вступать в силу несколько минут.
