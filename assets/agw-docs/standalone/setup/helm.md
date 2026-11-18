Используйте автономный Helm-чарт, если вам нужна автономная модель agentgateway, но запуск процесса и открытие доступа к нему вы хотите поручить Kubernetes. Чарт запускает тот же исполняемый файл и читает тот же файл конфигурации, что и установки исполняемого файла и Docker. Вы передаёте файл через значения Helm, а чарт помещает его в ConfigMap, читаемый прокси при запуске.

> [!TIP]
> Этот чарт устанавливает agentgateway как один неуправляемый Deployment Kubernetes. Конфигурация управляется обновлением значений Helm; дополнительно можно подключить PostgreSQL для редактирования конфигурации через интерфейс. Если нужна управляемая система Kubernetes с управляющей плоскостью и ресурсами Gateway API, см. [Управляющая плоскость Kubernetes]({{< link-hextra path="/documentation/setup/install/kubernetes/" >}}).

{{< tabs >}}
{{% tab name="Что устанавливает чарт" %}}
Чарт создаёт следующие ресурсы. Каждый называется по имени релиза Helm — в этих примерах `{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}`.

| Ресурс | Имя | Назначение |
| --- | --- | --- |
| Deployment | `{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}` | Запускает прокси agentgateway. |
| ConfigMap | `{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}-config` | Содержит сформированный `config.yaml`, подключённый только для чтения по пути `/config`. |
| Service | `{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}` | Открывает доступ к слушателю шлюза. По умолчанию тип `LoadBalancer` и порт `80`, направленный на порт контейнера `4000`. |
| ServiceAccount | `{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}` | Удостоверение пода прокси. |{{< version exclude-if="1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
| PodDisruptionBudget | `{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}` | Защищает Deployment прокси с несколькими репликами при плановых прерываниях, когда `podDisruptionBudget.enabled` равно `true`, а минимальное число реплик больше `1`. |{{< /version >}}

Если вы выбрали другое имя релиза или пространство имён, соответственно изменяйте имена ресурсов и значения `-n` в командах документации.
{{% /tab %}}
{{% tab name="Что чарт не устанавливает" %}}
Установка Helm-чарта не включает следующее:

* Базу данных. Для новой установки шаги этого руководства предлагают [настроить базу данных](#database). Для быстрой проверки можно установить чарт без неё и позднее добавить [базу данных]({{< link-hextra path="/documentation/setup/database/#helm" >}}) к существующему релизу.
* Возможность записи через интерфейс, если не выбран режим `database`. Подробнее см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).
* PersistentVolumeClaim для постоянного хранения данных agentgateway.
* Service для административного порта. Вместо этого доступ к административному интерфейсу можно получить перенаправлением порта Deployment `{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}`.

Автономный Deployment Kubernetes через Helm также не включает возможности [{{< reuse "agw-docs/snippets/agentgateway.md" >}} для Kubernetes](https://docs.solo.io/agentgateway/kubernetes/latest/): управляющую плоскость, пользовательские ресурсы agentgateway и дополнительные сервисы ограничения частоты запросов, внешней аутентификации и WAF.
{{% /tab %}}
{{< /tabs >}}

## Перед началом работы {#before-you-begin}

{{< reuse "agw-docs/standalone/helm-standalone-prereqs.md" >}}

## Установка {#install}

Установите agentgateway с выбранной базой данных и значениями Helm.

{{% steps %}}

### Создание пространства имён {#namespace}

Создайте общее пространство имён для agentgateway и PostgreSQL. В примере используется пространство имён {{< reuse "agw-docs/snippets/namespace.md" >}} по умолчанию.

```sh
kubectl create namespace {{< reuse "agw-docs/snippets/namespace.md" >}}
```

Для другого пространства имён, например `agw`, создайте его и замените `{{< reuse "agw-docs/snippets/namespace.md" >}}` во всех командах и значениях руководства. Разместите PostgreSQL и его Secret в том же пространстве имён, что и agentgateway, и убедитесь, что имя хоста в `database.postgres.url` ему соответствует. При установке чарта также следуйте вкладке **Уникальное имя и пространство имён**, чтобы задать `namespaceOverride`.

### Настройка базы данных {#database}

Чарт не устанавливает базу данных. Режим `readonly` по умолчанию не позволяет сохранять изменения через интерфейс. Для аналитики LLM, журналов, бюджетов ключей API и других возможностей нужна отдельная база данных. Полный список см. в разделе [Возможности, требующие базы данных]({{< link-hextra path="/documentation/setup/database/#features-that-need-a-database" >}}).

Для рабочей среды используйте управляемый сервис PostgreSQL или оператор с резервным копированием и переключением при отказе. Следующие шаги позволяют развернуть один тестовый экземпляр. Для установки без базы данных перейдите к [созданию значений Helm](#values).

{{< reuse "agw-docs/standalone/helm-postgres-deploy.md" >}}

### Создание значений Helm {#values}

Создайте файл `values.yaml` с конфигурацией agentgateway. Чарт преобразует значение `config` в файл конфигурации прокси.

{{< tabs >}}
{{% tab name="С PostgreSQL" %}}
Укажите чарту базу данных, развёрнутую на предыдущем шаге.

```sh
cat <<'EOF' > values.yaml
mode: database
database:
  postgres:
    url: postgres://agw:${POSTGRES_PASSWORD}@postgres.{{< reuse "agw-docs/snippets/namespace.md" >}}.svc.cluster.local:5432/agw
extraEnv:
- name: POSTGRES_PASSWORD
  valueFrom:
    secretKeyRef:
      name: agentgateway-postgres
      key: POSTGRES_PASSWORD
config:
  gateways:
    default:
      port: 4000
  llm:
    providers: []
    models: []
    virtualModels: []
  mcp:
    targets: []
EOF
```

{{< reuse "agw-docs/snippets/review-table.md" >}}

| Параметр | Описание |
| --- | --- |
| `mode` | Задайте `database` для сохранения изменений интерфейса в PostgreSQL. ConfigMap остаётся базовой конфигурацией только для чтения. Чарт задаёт `config.storage.mode` равным `hybrid` и выводит `config.database.url` из `database.postgres.url`. Не задавайте эти поля в `config`. См. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/#helm" >}}). |
| `database.postgres.url` | URL подключения PostgreSQL. Используйте `postgres://` или `postgresql://` и Service `postgres` в пространстве имён релиза. Ссылка `${POSTGRES_PASSWORD}` не даёт паролю попасть в ConfigMap. Журналы запуска содержат разрешённый URL, включая пароль. Ограничьте доступ к журналам пода. |
| `extraEnv` | Задаёт переменную окружения `POSTGRES_PASSWORD` контейнера прокси из Secret PostgreSQL. |
| `config.gateways.default.port` | Порт шлюза по умолчанию. Созданный чартом Service направляет трафик на порт `4000`. |
| `config.llm`, `config.mcp` | Определите эти разделы, чтобы добавлять провайдеров LLM, модели и серверы MCP через интерфейс. В режиме `database` интерфейс может добавлять ресурсы в существующие разделы, но не создавать разделы. См. [Разделы должны существовать в файле]({{< link-hextra path="/documentation/setup/storage/#sections-must-exist" >}}). |
{{% /tab %}}
{{% tab name="Без базы данных" %}}
Установите в режиме `readonly` по умолчанию. Значения Helm будут единственным источником конфигурации, а интерфейс не сможет сохранять изменения. О последующем подключении базы данных см. [База данных]({{< link-hextra path="/documentation/setup/database/#helm" >}}).

```sh
cat <<'EOF' > values.yaml
config:
  gateways:
    default:
      port: 4000
EOF
```
{{% /tab %}}
{{< /tabs >}}

### Установка чарта {#install-chart}

Установите автономный Helm-чарт с вашим файлом значений.

{{< tabs >}}
{{% tab name="Последняя версия" %}}
```sh
helm upgrade -i {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
  {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
  --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
  --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}} \
  -f values.yaml
```
{{% /tab %}}
{{% tab name="Ночная сборка" %}}
```sh
helm upgrade -i {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
  {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
  --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
  --version {{< reuse "agw-docs/versions/patch-dev.md" >}} \
  -f values.yaml
```
{{% /tab %}}
{{% tab name="Уникальное имя и пространство имён" %}}
Чтобы изменить имя релиза и пространство имён, задайте пространство имён релиза Helm и `namespaceOverride` равными пространству имён, созданному на первом шаге. Если используется PostgreSQL, Secret и имя хоста `database.postgres.url` должны относиться к тому же пространству имён.

Следующий пример устанавливает релиз Helm `agw` в пространстве имён `agw`.

```sh
helm upgrade -i agw \
  {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
  --namespace agw \
  --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}} \
  --set namespaceOverride=agw \
  -f values.yaml
```
{{% /tab %}}
{{< /tabs >}}

{{% /steps %}}

## Проверка установки {#verify-the-installation}

1. Убедитесь, что под agentgateway работает.

   ```sh
   kubectl get pods -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     -l app.kubernetes.io/name={{< reuse "agw-docs/standalone/helm-standalone-chart-name.md" >}}
   ```

   Пример вывода:

   ```txt
   NAME                                       READY   STATUS    RESTARTS   AGE
   {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}-6d5dc56bdb-792pt   1/1     Running   0          30s
   ```

   Если журналы пода показывают `failed to connect postgres database`, прокси не может подключиться к PostgreSQL. Если PostgreSQL ещё не готов, прокси повторяет попытки около 30 секунд и завершает работу. Если имя хоста не разрешается, он завершается сразу. В обоих случаях Kubernetes перезапускает под. Проверьте готовность пода PostgreSQL. Имя хоста в `database.postgres.url` должно соответствовать пространству имён Service `postgres`.

2. Просмотрите конфигурацию, сформированную чартом в ConfigMap.

   ```sh
   kubectl get configmap {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}-config \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}} -o jsonpath='{.data.config\.yaml}'
   ```

   При использовании PostgreSQL ожидается `storage.mode: hybrid` и URL базы данных с буквальной ссылкой `${POSTGRES_PASSWORD}`. Прокси разрешает её при запуске.

   Без базы данных ожидается `storage.mode: file` и отсутствие поля `database`.

   Пример вывода с PostgreSQL:

   ```yaml
   config:
     database:
       url: postgres://agw:${POSTGRES_PASSWORD}@postgres.{{< reuse "agw-docs/snippets/namespace.md" >}}.svc.cluster.local:5432/agw
     storage:
       mode: hybrid
   gateways:
     default:
       port: 4000
   llm:
     models: []
     providers: []
     virtualModels: []
   mcp:
     targets: []
   ```

3. Если используется PostgreSQL, проверьте наличие таблиц. Прокси создаёт их при первом запуске без отдельной миграции.

   ```sh
   kubectl exec -n {{< reuse "agw-docs/snippets/namespace.md" >}} deploy/postgres \
     -- psql -U agw -d agw -c '\dt'
   ```

   Ожидаются следующие таблицы, включая `request_logs` для журналов LLM и `agw_config_resources` для изменений конфигурации через интерфейс:

   ```txt
                          List of relations
    Schema |                 Name                 | Type  | Owner
   --------+--------------------------------------+-------+-------
    public | _agentgateway_request_log_migrations | table | agw
    public | agw_config_resources                 | table | agw
    public | budget_usage                         | table | agw
    public | request_log_payloads                 | table | agw
    public | request_logs                         | table | agw
   (5 rows)
   ```

## Открытие интерфейса {#open-the-ui}

Для быстрого доступа настройте перенаправление порта Deployment `{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}` и откройте путь `/ui`.

1. Настройте перенаправление административного порта.

   ```sh
   kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 15000:15000
   ```

2. Откройте в браузере путь `/ui`: [http://localhost:15000/ui](http://localhost:15000/ui)

   {{< reuse-image src="img/agentgateway-ui-landing.png" srcDark="img/agentgateway-ui-landing-dark.png" >}}

3. Проверьте возможность сохранения изменений через интерфейс.

   ```sh
   curl -s http://localhost:15000/api/runtime | jq '.ui.configStoreMode'
   ```

   Для хранения в PostgreSQL ожидается `hybrid`. В режиме чарта `readonly` результат равен `file`, и сохранение через интерфейс завершается ошибкой.

   Пример вывода:

   ```txt
   "hybrid"
   ```

Перенаправление порта — быстрый способ посмотреть интерфейс в кластере. О выделении отдельного шлюза для доступа без перенаправления порта, защите OIDC и публикации на собственном имени хоста см. [Интерфейс]({{< link-hextra path="/documentation/setup/ui/" >}}).

## Основные значения Helm {#common-helm-values}

{{< reuse "agw-docs/standalone/helm-standalone-values-table.md" >}}

{{< version exclude-if="1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
### Создание PodDisruptionBudget {#helm-pdb}

Используйте PodDisruptionBudget (PDB), чтобы сохранять доступность одного пода прокси при плановых прерываниях. Чарт создаёт PDB только когда `podDisruptionBudget.enabled` равно `true`, а минимальное число реплик больше `1`. Минимальное число реплик — `replicaCount` либо `autoscaling.minReplicas`, когда `autoscaling.enabled` равно `true`.

1. Обновите релиз Helm, задав несколько реплик и включив PDB.

   ```sh
   helm upgrade {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
     --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --reuse-values \
     --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}} \
     --set replicaCount=2 \
     --set podDisruptionBudget.enabled=true \
     --set podDisruptionBudget.minAvailable=1
   ```

   | Значение | Описание |
   | --- | --- |
   | `replicaCount` | Должно быть больше `1`. Для одной реплики чарт не создаёт PDB. Если `autoscaling.enabled` равно `true`, чарт проверяет `autoscaling.minReplicas`. |
   | `podDisruptionBudget.enabled` | Задайте `true` для создания PDB. |
   | `podDisruptionBudget.minAvailable` | Задаёт `spec.minAvailable`. Значение по умолчанию — `1`. |{{< version include-if="1.6.x" >}}
   | `podDisruptionBudget.maxUnavailable` | Задаёт `spec.maxUnavailable`. Для использования вместо `minAvailable` также сбросьте значение по умолчанию `minAvailable` через `--set-string podDisruptionBudget.minAvailable=`. Иначе PDB задаёт оба поля, и Kubernetes отклоняет его. |{{< /version >}}{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
   | `podDisruptionBudget.maxUnavailable` | Задаёт `spec.maxUnavailable`. При ненулевом числе или непустой строке в `podDisruptionBudget.maxUnavailable` поле имеет приоритет над `minAvailable`. Чарт формирует `spec.maxUnavailable` и опускает `spec.minAvailable`. |{{< /version >}}
   | `podDisruptionBudget.unhealthyPodEvictionPolicy` | Задаёт `spec.unhealthyPodEvictionPolicy`, если значение непустое. |

2. Убедитесь, что Kubernetes создал PDB для релиза.

   ```sh
   kubectl get poddisruptionbudget {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     -o jsonpath='{.spec.minAvailable}'
   ```

   Ожидаемый вывод:

   ```txt
   1
   ```

### Автоматическое масштабирование прокси {#helm-autoscaling}

Включите HorizontalPodAutoscaler (HPA) чарта для изменения числа подов прокси по использованию CPU или памяти. Кластер должен предоставлять API метрик ресурсов Kubernetes, обычно через Metrics Server. Целевое использование задаётся в процентах от запрошенных подами ресурсов, поэтому задайте requests для каждого ресурса, используемого как сигнал масштабирования.

1. Сохраните настройки автомасштабирования в файле значений. Этот пример поддерживает от двух до пяти реплик, целевое использование CPU 80% и отключает целевой показатель памяти, заданный чартом по умолчанию.

   Для политик масштабирования и окон стабилизации задайте `autoscaling.behavior`. Для собственных аннотаций HPA задайте `autoscaling.annotations`. Все значения чарта приведены в [справочнике Helm]({{< link-hextra path="/reference/helm/" >}}).

   ```yaml
   cat <<'EOF' > autoscaling-values.yaml
   autoscaling:
     enabled: true
     minReplicas: 2
     maxReplicas: 5
     targetCPUUtilizationPercentage: 80
     targetMemoryUtilizationPercentage: 0
   resources:
     requests:
       cpu: 100m
       memory: 128Mi
   EOF
   ```

   | Значение | Описание |
   | --- | --- |
   | `autoscaling.enabled` | Создаёт HPA `autoscaling/v2` для Deployment прокси. Числом реплик управляет HPA вместо `replicaCount`. |
   | `autoscaling.minReplicas`, `autoscaling.maxReplicas` | Минимальное и максимальное число реплик. Если также включён PDB, сохраняйте `minReplicas` больше `1`. |
   | `autoscaling.targetCPUUtilizationPercentage` | Целевое использование CPU в процентах от запрошенного CPU. По умолчанию `80`. Задайте `0`, чтобы исключить этот сигнал масштабирования. |
   | `autoscaling.targetMemoryUtilizationPercentage` | Целевое использование памяти в процентах от запрошенной памяти. По умолчанию `80`. Задайте `0`, чтобы исключить этот сигнал масштабирования. Оставьте включённым хотя бы один сигнал. |
   | `resources.requests` | Запрашиваемые ресурсы, используемые при расчёте использования. |

2. Обновите релиз, сохранив существующие значения.

   ```sh
   helm upgrade {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
     --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --reuse-values \
     --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}} \
     -f autoscaling-values.yaml
   ```

3. Проверьте HPA и его метрики. Если использование равно `<unknown>`, изучите события HPA и убедитесь, что API метрик ресурсов доступен.

   ```sh
   kubectl get hpa {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   kubectl describe hpa {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

{{< /version >}}

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
### Использование существующего Secret с ключом сессии {#helm-session-secret}

Agentgateway шифрует выдаваемые клиентам идентификаторы сессий MCP ключом AES-256-GCM. Если ключ не задан, поведение зависит от значения чарта `mode`.

* В режиме `database` agentgateway генерирует ключ при запуске и сохраняет его в PostgreSQL, поэтому все реплики используют один ключ.
* В режиме `readonly` по умолчанию agentgateway не может сохранить сгенерированный ключ в ConfigMap только для чтения, поэтому идентификаторы сессий кодируются, но не шифруются. При запуске прокси записывает `failed to write generated session key` и `no session key configured; MCP session IDs are not encrypted` в журнал.

Задайте `session.secretName`, чтобы читать ключ из существующего Secret Kubernetes вместо записи в `config.session.key`, который чарт хранит в ConfigMap. Чарт передаёт запись `key` из Secret контейнеру прокси как переменную окружения `SESSION_KEY`. `SESSION_KEY` имеет приоритет над `config.session.key` и сгенерированным ключом. Подробнее см. [Ключ сессии]({{< link-hextra path="/integrations/mcp/servers/http/#session-key" >}}).

> [!NOTE]
> Все реплики прокси читают один Secret, поэтому любая реплика может расшифровать идентификатор сессии, выданный другой. При смене ключа, в том числе при задании Secret релизу, ранее использовавшему сгенерированный ключ или работавшему без ключа, agentgateway возвращает `404 Not Found` для идентификаторов сессий, зашифрованных прежним ключом. Клиенты MCP должны начать новую сессию.

1. Создайте Secret с записью `key`. Ключ должен содержать 32 случайных байта в виде 64 шестнадцатеричных символов. При другой длине или формате прокси не запускается.

   ```sh
   kubectl create secret generic agentgateway-session-key \
     --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --from-literal=key="$(openssl rand -hex 32)"
   ```

2. Обновите релиз Helm и задайте `session.secretName` равным имени Secret.

   ```sh
   helm upgrade {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} \
     --namespace {{< reuse "agw-docs/snippets/namespace.md" >}} \
     --reuse-values \
     --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}} \
     --set session.secretName=agentgateway-session-key
   ```

   | Значение | Описание |
   | --- | --- |
   | `session.secretName` | Имя существующего Secret в том же пространстве имён, что и Deployment прокси. Secret должен содержать запись `key`. Не задавайте это значение, чтобы оставить `SESSION_KEY` незаданным. |

3. Дождитесь завершения обновления. Если оно не завершается, проверьте наличие `invalid session persistence key SESSION_KEY` в журналах прокси: это означает, что ключ не состоит из 64 шестнадцатеричных символов.

   ```sh
   kubectl rollout status deployment/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

4. Убедитесь, что Deployment читает Secret.

   ```sh
   kubectl get deployment {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} \
     -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     -o jsonpath='{.spec.template.spec.containers[*].env[?(@.name=="SESSION_KEY")].valueFrom.secretKeyRef.name}'
   ```

   Ожидаемый вывод:

   ```txt
   agentgateway-session-key
   ```

{{< /version >}}

## Удаление {#uninstall}

1. Удалите релиз Helm.

   ```sh
   helm uninstall {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

2. Удалите пространство имён.

   > [!WARNING]
   > Эта команда удаляет все ресурсы пространства имён. Если PostgreSQL развёрнут там же, команда также удаляет его PersistentVolumeClaim и сохранённые данные.

   ```sh
   kubectl delete namespace {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

## Следующие шаги {#next-steps}

* [Настройте интерфейс]({{< link-hextra path="/documentation/setup/ui/" >}}), выделив ему отдельный шлюз и защитив с помощью OIDC.
* [Добавьте конфигурацию через интерфейс]({{< link-hextra path="/documentation/setup/storage/#add-configuration-in-the-ui" >}}) и проверьте её сохранность после перезапуска.
* [Проверьте журналирование запросов]({{< link-hextra path="/documentation/setup/database/#verify" >}}), отправив запрос LLM.
* [Обновите конфигурацию]({{< link-hextra path="/documentation/setup/update/" >}}) через значения Helm.
* [Обновите agentgateway]({{< link-hextra path="/documentation/operations/upgrade/" >}}) до новой версии чарта.
