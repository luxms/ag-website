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
