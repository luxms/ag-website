---
title: cert-manager
weight: 10
description: Автоматическое управление сертификатами TLS для agentgateway
---

[cert-manager]() автоматизирует управление сертификатами TLS в Kubernetes. Используйте его для автоматического получения и продления сертификатов agentgateway.

## Зачем использовать cert-manager с agentgateway? {#why-use-cert-manager-with-agentgateway}

- **Автоматическое получение** — запрос сертификатов у Let's Encrypt или других центров сертификации
- **Автоматическое продление** — сертификаты продлеваются до истечения срока действия
- **Несколько типов издателей** — поддержка ACME, Vault, Venafi и самоподписанных сертификатов
- **Интеграция с Gateway API** — встроенная поддержка ресурсов Gateway

## Перед началом работы {#before-you-begin}

Установите cert-manager:

```bash
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.14.0/cert-manager.yaml
```

## Создание ClusterIssuer {#create-a-clusterissuer}

Для Let's Encrypt:

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: admin@example.com
    privateKeySecretRef:
      name: letsencrypt-prod-key
    solvers:
    - http01:
        ingress:
          class: nginx
```

## Интеграция с Gateway API {#gateway-api-integration}

cert-manager может автоматически получать сертификаты для ресурсов Gateway:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: agentgateway
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  gatewayClassName: agentgateway
  listeners:
  - name: https
    protocol: HTTPS
    port: 443
    hostname: "ai.example.com"
    tls:
      mode: Terminate
      certificateRefs:
      - name: ai-example-com-tls
```

cert-manager автоматически:
1. Обнаруживает, что Gateway нужен сертификат
2. Создаёт ресурс Certificate
3. Выполняет проверку ACME
4. Сохраняет сертификат в указанном Secret

## Создание сертификата вручную {#manual-certificate}

Для более полного контроля создайте Certificate вручную:

```yaml
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: ai-example-com
spec:
  secretName: ai-example-com-tls
  issuerRef:
    name: letsencrypt-prod
    kind: ClusterIssuer
  dnsNames:
  - ai.example.com
  - api.example.com
```

Затем укажите его в конфигурации agentgateway:

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 443
    protocol: HTTPS
    tls:
      cert: /certs/tls.crt
      key: /certs/tls.key
routes:
- backends:
  - mcp:
      targets:
      - name: my-server
        stdio:
          cmd: npx
          args: ["@modelcontextprotocol/server-everything"]
```

## Самоподписанные сертификаты для разработки {#self-signed-certificates-for-development}

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: selfsigned
spec:
  selfSigned: {}
---
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: agentgateway-dev
spec:
  secretName: agentgateway-dev-tls
  issuerRef:
    name: selfsigned
    kind: ClusterIssuer
  dnsNames:
  - localhost
  - agentgateway.local
```

## Дополнительные сведения {#learn-more}

- [Документация cert-manager](https://cert-manager.io/docs/)
- [Слушатели и TLS]({{< link-hextra path="/documentation/configuration/listeners" >}})
- [Управляющий компонент Kubernetes]({{< link-hextra path="/documentation/setup/install/kubernetes/" >}})
