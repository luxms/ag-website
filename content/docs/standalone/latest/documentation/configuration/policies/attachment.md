---
title: Точки применения
weight: 10
description: "Узнайте, как применять политики к различным ресурсам agentgateway."
---

Для точного управления трафиком применяйте политики на уровне шлюза или {{< gloss "Listener" >}}слушателя{{< /gloss >}}, {{< gloss "Route" >}}маршрута{{< /gloss >}} либо {{< gloss "Backend" >}}бэкенда{{< /gloss >}}.

## Этапы {#phases}

Политики, заданные на нескольких уровнях, применяются на каждом из этих уровней.

|Раздел|Доступные политики|Этап|
|-|-|-|
|Шлюз или слушатель|{{< gloss "JWT (JSON Web Token)" >}}JWT{{< /gloss >}}, Внешняя авторизация, {{< gloss "ExtProc (External Processing)" >}}Внешняя обработка{{< /gloss >}}, {{< gloss "Transformation" >}}Преобразование{{< /gloss >}}, Базовая {{< gloss "Authentication (AuthN)" >}}аутентификация{{< /gloss >}}, {{< gloss "API Key" >}}API-ключ{{< /gloss >}} для аутентификации|Выполняются до выбора маршрута|
|Маршрут|Все политики|Выполняются после выбора маршрута, до выбора бэкенда|
|Бэкенд|TLS бэкенда, аутентификация бэкенда, HTTP бэкенда, TCP бэкенда, ИИ/LLM, авторизация MCP, аутентификация MCP, внешняя авторизация, изменение заголовков|Выполняются после выбора бэкенда|

## Пример конфигурации политик {#example-policy-configuration}

В следующем примере конфигурации используется по одной политике каждого типа.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
    # Gateway level policy
    # Enforces that incoming requests have a valid {{< gloss "API Key" >}}API key{{< /gloss >}}
    apiKey:
      mode: strict
      keys:
      - key: sk-testkey-1
        metadata:
          user: test
          role: admin
routes:
# Route level policy
# Adds a header (based on a {{< gloss "CEL (Common Expression Language)" >}}CEL{{< /gloss >}} expression) with the authenticated user (based on the API key)
- policies:
    transformations:
      request:
        set:
          x-authenticated-user: apiKey.user
  backends:
  - host: localhost:8080
    # Backend level policy
    # Adds an Authorization header to outgoing requests
    policies:
      backendAuth:
        key: my-authorization-header
```

## Другие руководства по настройке политик {#more-policy-configuration-guides}

Подробнее о доступных политиках см. в следующих руководствах:

{{< cards >}}
   {{< card path="/documentation/configuration/traffic-management" title="Управление трафиком" >}}
   {{< card path="/documentation/configuration/resiliency" title="Отказоустойчивость" >}}
   {{< card path="/documentation/configuration/security" title="Безопасность" >}}
{{< /cards >}}
