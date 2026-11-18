1. Создайте Secret с учётными данными базы данных. PostgreSQL и прокси используют один Secret, поэтому пароль не попадает в значения Helm.

   Этот тестовый пример создаёт пользователя `agw` с паролем `password`. В собственном пароле используйте только буквы и цифры. Пароль входит в URL подключения, где символы `@`, `:` и `/` имеют специальное значение.

   ```sh
   kubectl create secret generic agentgateway-postgres \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --from-literal=POSTGRES_USER=agw \
     --from-literal=POSTGRES_PASSWORD='password' \
     --from-literal=POSTGRES_DB=agw
   ```

2. Разверните PostgreSQL с PersistentVolumeClaim, использующим StorageClass кластера по умолчанию. Том сохраняет журналы запросов и конфигурацию веб-интерфейса при перезапуске пода PostgreSQL.

   ```sh
   kubectl apply -n {{< reuse "agw-docs/snippets/namespace.md" >}} -f - <<'EOF'
   apiVersion: v1
   kind: PersistentVolumeClaim
   metadata:
     name: postgres-data
   spec:
     accessModes:
     - ReadWriteOnce
     resources:
       requests:
         storage: 1Gi
   ---
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: postgres
   spec:
     replicas: 1
     strategy:
       type: Recreate
     selector:
       matchLabels:
         app: postgres
     template:
       metadata:
         labels:
           app: postgres
       spec:
         containers:
         - name: postgres
           image: postgres:{{< reuse "agw-docs/versions/postgres.md" >}}
           envFrom:
           - secretRef:
               name: agentgateway-postgres
           env:
           - name: PGDATA
             value: /var/lib/postgresql/data/pgdata
           ports:
           - containerPort: 5432
           readinessProbe:
             exec:
               command: ["sh", "-c", "pg_isready -U \"$POSTGRES_USER\" -d \"$POSTGRES_DB\""]
             periodSeconds: 5
           volumeMounts:
           - name: data
             mountPath: /var/lib/postgresql/data
         volumes:
         - name: data
           persistentVolumeClaim:
             claimName: postgres-data
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: postgres
   spec:
     selector:
       app: postgres
     ports:
     - port: 5432
       targetPort: 5432
   EOF
   ```

3. Убедитесь, что PostgreSQL готов, а его PersistentVolumeClaim имеет состояние `Bound`. Под становится готовым, когда PostgreSQL начинает принимать подключения.

   ```sh
   kubectl rollout status deploy/postgres -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   kubectl get pvc postgres-data -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

   Пример вывода:

   ```txt
   deployment "postgres" successfully rolled out
   NAME            STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   AGE
   postgres-data   Bound    pvc-32a0dca7-4ddd-458c-85a4-1b1b9d37140c   1Gi        RWO            standard       13s
   ```

   Если заявка остаётся в состоянии `Pending`, проверьте наличие StorageClass по умолчанию в кластере. Для выбора StorageClass задайте `spec.storageClassName` в PersistentVolumeClaim. Также можно использовать управляемый сервис PostgreSQL.
