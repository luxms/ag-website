---
title: Примеры настройки трассировок
weight: 30
description: "Примеры экспорта трассировок agentgateway в распространённые OTLP-совместимые бэкенды, включая OpenTelemetry Collector, Jaeger и SaaS-платформы."
aliases:
  - configs/saas/
---

Agentgateway экспортирует трассировки в любой OTLP-совместимый бэкенд. Значение `host` в `frontendPolicies.tracing` зависит от способа установки agentgateway и расположения приёмника OTLP.

| Способ установки | Значение `host` | Примечания |
|----------------|--------------|-------|
| Исполняемый файл | `localhost:4317` | Запустите приёмник OTLP отдельным процессом или контейнером Docker на том же хосте. |
| Docker | `host.docker.internal:4317` | {{< reuse "agw-docs/standalone/observability/docker-collector-host.md" >}} |
| Docker Compose | `<service-name>:4317` | Добавьте приёмник как сервис, работающий вместе с agentgateway. В качестве хоста используйте имя сервиса Docker. |
| Kubernetes (Helm) | `<service>.<namespace>.svc.cluster.local:4317` | Разверните приёмник OTLP отдельным релизом Helm. Например, установите чарт Helm Jaeger с приёмником OTLP и веб-интерфейсом Jaeger для просмотра трассировок. В качестве хоста используйте DNS-имя сервиса Kubernetes. |

Выберите одно из следующих руководств для настройки бэкенда трассировок.