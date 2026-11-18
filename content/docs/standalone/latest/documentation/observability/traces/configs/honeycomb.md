---
title: Honeycomb
weight: 40
description: "Экспортируйте трассировки agentgateway в Honeycomb через конечную точку приёма OTLP."
---

[Honeycomb](https://www.honeycomb.io/) — платформа наблюдаемости. Вы можете отправлять трассировки напрямую в Honeycomb, добавляя API-ключ в заголовок каждого запроса экспорта.

{{< tabs >}}
{{% tab name="Исполняемый файл и Docker" %}}

Добавьте следующую конфигурацию трассировки в `config.yaml`. Замените `<your-honeycomb-api-key>` своим API-ключом Honeycomb.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: api.honeycomb.io:443
    protocol: grpc
    randomSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          x-honeycomb-team: "<your-honeycomb-api-key>"
```

{{% /tab %}}
{{% tab name="Kubernetes (Helm)" %}}

Добавьте следующие настройки в `values.yaml` agentgateway. Замените `<your-honeycomb-api-key>` своим API-ключом Honeycomb.

```yaml
config:
  frontendPolicies:
    tracing:
      host: api.honeycomb.io:443
      protocol: grpc
      randomSampling: true
      policies:
        backendTLS: {}
        requestHeaderModifier:
          set:
            x-honeycomb-team: "<your-honeycomb-api-key>"
```

Примените изменение с помощью обновления Helm.

{{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

{{% /tab %}}
{{< /tabs >}}

> [!NOTE]
> Чтобы отправлять трассировки в конкретный набор данных Honeycomb, добавьте заголовок `x-honeycomb-dataset` вместе с `x-honeycomb-team`.
