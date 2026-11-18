---
title: External DNS
weight: 20
description: Автоматическое управление DNS для agentgateway
---

[External DNS](https://github.com/kubernetes-sigs/external-dns) автоматически управляет записями DNS для ресурсов Kubernetes. Используйте его для автоматического создания записей DNS конечных точек agentgateway.

## Зачем использовать External DNS с agentgateway? {#why-use-external-dns-with-agentgateway}

- **Автоматический DNS** — записи DNS создаются автоматически из ресурсов Gateway/Service
- **Несколько провайдеров** — AWS Route53, Google Cloud DNS, Cloudflare, Azure DNS и другие
- **Синхронизация при изменениях** — записи обновляются при изменении ресурсов
- **Управление TTL** — настраиваемый TTL DNS

## Перед началом работы {#before-you-begin}

Установите External DNS для своего облачного провайдера. Пример для AWS Route53:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: external-dns
spec:
  selector:
    matchLabels:
      app: external-dns
  template:
    metadata:
      labels:
        app: external-dns
    spec:
      serviceAccountName: external-dns
      containers:
      - name: external-dns
        image: registry.k8s.io/external-dns/external-dns:v0.14.0
        args:
        - --source=gateway-httproute
        - --provider=aws
        - --aws-zone-type=public
        - --registry=txt
        - --txt-owner-id=my-cluster
```

## Интеграция с Gateway API {#gateway-api-integration}

External DNS может читать имена хостов из ресурсов Gateway:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: agentgateway
spec:
  gatewayClassName: agentgateway
  listeners:
  - name: https
    protocol: HTTPS
    port: 443
    hostname: "ai.example.com"  # External DNS creates this record
    tls:
      mode: Terminate
      certificateRefs:
      - name: ai-example-com-tls  # A TLS Secret for ai.example.com
```

Слушателю HTTPS нужен блок `tls` с сертификатом. Для автоматической выдачи и продления сертификата см. [интеграцию с cert-manager](../../networking/cert-manager).

External DNS автоматически:
1. Отслеживает ресурсы Gateway
2. Извлекает имя хоста
3. Создаёт или обновляет записи DNS, указывающие на внешний IP-адрес Gateway

## Имена хостов HTTPRoute {#httproute-hostnames}

External DNS также читает имена хостов из HTTPRoute:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: ai-api
  annotations:
    external-dns.alpha.kubernetes.io/hostname: api.example.com
spec:
  parentRefs:
  - name: agentgateway
  hostnames:
  - "api.example.com"
  rules:
  - backendRefs:
    - name: agentgateway
      port: 3000
```

## Аннотации {#annotations}

Управляйте поведением External DNS с помощью аннотаций:

```yaml
metadata:
  annotations:
    # Set specific hostname
    external-dns.alpha.kubernetes.io/hostname: ai.example.com
    # Set TTL
    external-dns.alpha.kubernetes.io/ttl: "300"
    # Use specific target
    external-dns.alpha.kubernetes.io/target: 1.2.3.4
```

## Примеры провайдеров {#provider-examples}

### Cloudflare {#cloudflare}

```yaml
args:
- --source=gateway-httproute
- --provider=cloudflare
- --cloudflare-proxied  # Enable Cloudflare proxy
env:
- name: CF_API_TOKEN
  valueFrom:
    secretKeyRef:
      name: cloudflare-credentials
      key: api-token
```

### Google Cloud DNS {#google-cloud-dns}

```yaml
args:
- --source=gateway-httproute
- --provider=google
- --google-project=my-project
```

### Azure DNS {#azure-dns}

```yaml
args:
- --source=gateway-httproute
- --provider=azure
- --azure-resource-group=my-rg
- --azure-subscription-id=my-sub-id
```

## Дополнительные сведения {#learn-more}

- [Документация External DNS](https://github.com/kubernetes-sigs/external-dns)
- [Интеграция с cert-manager](../../networking/cert-manager)
- [Управляющий компонент Kubernetes]({{< link-hextra path="/documentation/setup/install/kubernetes/" >}})
