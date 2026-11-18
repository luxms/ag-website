---
title: Grafana Cloud
weight: 50
description: "Экспортируйте трассировки agentgateway в Grafana Cloud через конечную точку приёма OTLP."
---

[Grafana Cloud](https://grafana.com/products/cloud/) — управляемая платформа наблюдаемости. Вы можете отправлять трассировки напрямую в конечную точку OTLP Grafana Cloud, добавляя заголовок `Authorization` со значением в Base64 в каждый запрос экспорта.

Найдите конечную точку OTLP и учётные данные экземпляра в Grafana Cloud в разделе **Connections** → **OpenTelemetry**.

{{< tabs >}}
{{% tab name="Исполняемый файл и Docker" %}}

Добавьте следующую конфигурацию трассировки в `config.yaml`. Замените `host` конечной точкой OTLP Grafana Cloud, а значение `Authorization` — строкой `instance-id:api-token` в кодировке Base64.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  tracing:
    host: <your-grafana-otlp-endpoint>:443
    protocol: grpc
    randomSampling: true
    policies:
      backendTLS: {}
      requestHeaderModifier:
        set:
          Authorization: "Basic <base64-encoded-instance-id:api-token>"
```

{{% /tab %}}
{{% tab name="Kubernetes (Helm)" %}}

Добавьте следующие настройки в `values.yaml` agentgateway. Замените `host` конечной точкой OTLP Grafana Cloud, а значение `Authorization` — строкой `instance-id:api-token` в кодировке Base64.

```yaml
config:
  frontendPolicies:
    tracing:
      host: <your-grafana-otlp-endpoint>:443
      protocol: grpc
      randomSampling: true
      policies:
        backendTLS: {}
        requestHeaderModifier:
          set:
            Authorization: "Basic <base64-encoded-instance-id:api-token>"
```

Примените изменение с помощью обновления Helm.

{{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

{{% /tab %}}
{{< /tabs >}}

> [!TIP]
> Чтобы получить токен в кодировке Base64, выполните: `echo -n "<instance-id>:<api-token>" | base64`
