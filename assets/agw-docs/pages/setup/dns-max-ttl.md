{{< conditional-text exclude-if="standalone" >}}Прокси использует DNS для разрешения имён хостов бэкендов, например хоста статического ресурса {{< reuse "agw-docs/snippets/backend.md" >}}, провайдера LLM или назначения динамического прокси прямого направления. Сервисы Kubernetes не используют DNS, поскольку прокси получает их конечные точки от плоскости управления.{{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}Agentgateway использует DNS для разрешения имён хостов бэкендов, например бэкендов `host`, провайдеров LLM и динамических бэкендов.{{< /conditional-text >}} Полученные адреса хранятся в кэше до истечения времени жизни (TTL) записи DNS, но не менее 5 секунд. Если адреса хоста меняются до истечения объявленного TTL, шлюз направляет запросы на прежние адреса до следующего разрешения имени. Чтобы обновлять адреса раньше, задайте максимальный TTL через `config.dns.maxTtl`.

{{< conditional-text exclude-if="standalone" >}}
У параметра `config.dns.maxTtl` нет отдельного поля. Задайте его в разделе `rawConfig` ресурса {{< reuse "agw-docs/snippets/gatewayparameters.md" >}}.

1. Проверьте, ссылается ли Gateway на ресурс {{< reuse "agw-docs/snippets/gatewayparameters.md" >}}.

   ```sh
   kubectl get gateway agentgateway-proxy -n {{< reuse "agw-docs/snippets/namespace.md" >}} -o jsonpath='{.spec.infrastructure.parametersRef}'
   ```

   Если команда вернула ссылку, не создавайте новый ресурс: изменение на шаге 3 заменяет ссылку. Добавьте `config.dns.maxTtl` в раздел `rawConfig` указанного ресурса и перейдите к шагу 4. Если вывод пуст, перейдите к шагу 2.

2. Создайте ресурс {{< reuse "agw-docs/snippets/gatewayparameters.md" >}}, который ограничивает время кэширования DNS 30 секундами. Значение `rawConfig` у Gateway целиком заменяет `rawConfig` у GatewayClass. Эти значения не объединяются.

   ```yaml
   kubectl apply -f- <<EOF
   apiVersion: {{< reuse "agw-docs/snippets/api-version.md" >}}
   kind: {{< reuse "agw-docs/snippets/gatewayparameters.md" >}}
   metadata:
     name: dns-max-ttl
     namespace: {{< reuse "agw-docs/snippets/namespace.md" >}}
   spec:
     rawConfig:
       config:
         dns:
           maxTtl: 30s
   EOF
   ```

   | Параметр | Описание |
   | -- | -- |
   | `spec.rawConfig.config.dns.maxTtl` | Максимальное время хранения полученного адреса в кэше независимо от TTL записи. Укажите длительность с единицей измерения, например `30s` или `1m`. Значение `0s` отключает кэш: прокси разрешает имя хоста каждый раз, когда ему нужен адрес. Значение меньше 5 секунд также заменяет минимальный TTL. По умолчанию действует TTL записи. |

3. Добавьте в Gateway ссылку на ресурс {{< reuse "agw-docs/snippets/gatewayparameters.md" >}}.

   ```sh
   kubectl patch gateway agentgateway-proxy -n {{< reuse "agw-docs/snippets/namespace.md" >}} --type merge \
     -p '{"spec":{"infrastructure":{"parametersRef":{"group":"{{< reuse "agw-docs/snippets/group.md" >}}","kind":"{{< reuse "agw-docs/snippets/gatewayparameters.md" >}}","name":"dns-max-ttl"}}}}'
   ```

4. Дождитесь запуска новых подов прокси. Изменение `rawConfig` перезапускает прокси.

   ```sh
   kubectl rollout status deployment/agentgateway-proxy -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```

5. Проверьте параметр в конфигурации прокси.

   ```sh
   kubectl port-forward deployment/agentgateway-proxy -n {{< reuse "agw-docs/snippets/namespace.md" >}} 15000 & PF_PID=$!
   sleep 2
   curl -s localhost:15000/config_dump | jq '.config.dns.maxTtl'
   kill $PF_PID
   ```

   Пример вывода:

   ```console
   "30s"
   ```

6. При необходимости уберите ссылку из Gateway и удалите ресурс {{< reuse "agw-docs/snippets/gatewayparameters.md" >}}. Прокси перезапустится со временем кэширования DNS по умолчанию. Если на шаге 1 вы добавили параметр в существующий ресурс, удалите из него только этот параметр.

   ```sh
   kubectl patch gateway agentgateway-proxy -n {{< reuse "agw-docs/snippets/namespace.md" >}} --type json \
     -p '[{"op":"remove","path":"/spec/infrastructure/parametersRef"}]'
   kubectl delete {{< reuse "agw-docs/snippets/gatewayparameters.md" >}} dns-max-ttl -n {{< reuse "agw-docs/snippets/namespace.md" >}}
   ```
{{< /conditional-text >}}
{{< conditional-text include-if="standalone" >}}
В следующем примере время кэширования DNS ограничено 30 секундами.

```yaml
config:
  dns:
    maxTtl: 30s
```

| Параметр | Описание |
| -- | -- |
| `config.dns.maxTtl` | Максимальное время хранения полученного адреса в кэше независимо от TTL записи. Укажите длительность с единицей измерения, например `30s` или `1m`. Значение `0s` отключает кэш: agentgateway разрешает имя хоста каждый раз, когда ему нужен адрес. Значение меньше 5 секунд также заменяет минимальный TTL. По умолчанию действует TTL записи. |

`config.dns` — статический параметр. После его изменения перезапустите agentgateway. Проверьте параметр в выгрузке конфигурации agentgateway.

```sh
curl -s localhost:15000/config_dump | jq '.config.dns.maxTtl'
```

Пример вывода:

```console
"30s"
```
{{< /conditional-text >}}
