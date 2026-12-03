---
title: Маршрутизация инференса
weight: 50
description: Настройте маршрутизацию инференса для задач ИИ через Kubernetes Gateway API или в автономном режиме.
aliases:
  - ../inference/
---

Agentgateway поддерживает Kubernetes Gateway API Inference Extension в двух режимах развёртывания.

## Режим Kubernetes Gateway API {#kubernetes-gateway-api-mode}

В режиме Kubernetes Gateway API agentgateway работает как плоскость данных шлюза для ресурсов Gateway API. Вы устанавливаете CRD Inference Extension, создаёте `InferencePool` и направляете запросы в этот пул из `HTTPRoute`. Endpoint Picker Extension (EPP) служит расширением, выбирающим оптимальную конечную точку сервера моделей для каждого запроса инференса.

Используйте этот режим, если нужны интеграция Gateway API, ресурсы `InferencePool`, разделение трафика, сопоставление маршрутов и другие сетевые возможности Kubernetes.

{{% upstream %}}[Настройте маршрутизацию инференса в Kubernetes](/docs/kubernetes/latest/documentation/llm/inference/).{{% /upstream %}}{{% downstream %}}[Настройте маршрутизацию инференса в Kubernetes](/docs/kubernetes/latest/documentation/llm/inference/).{{% /downstream %}}

## Автономный режим планировщика запросов {#standalone-request-scheduler-mode}

В автономном режиме планировщика запросов agentgateway работает как sidecar-прокси вместе с EPP. Прокси и EPP взаимодействуют через localhost. Agentgateway использует локальную конфигурацию `inferenceRouting`, направляя запросы синтетическому сервису перед обращением к EPP за выбором конечной точки.

Используйте этот режим для однопользовательских окружений или отдельных заданий, где полный стек Gateway API создаёт излишние эксплуатационные затраты. В этом режиме [исходный Helm-чарт автономного развёртывания](https://github.com/llm-d/llm-d-router/tree/main/config/charts) может развернуть agentgateway как sidecar-прокси с `proxyType: agentgateway`.

Автономный режим планировщика запросов не поддерживает `InferencePool`. Конфигурация должна определять синтетический сервис верхнего уровня, например запись `services`, а бэкенд маршрута должен ссылаться на него. Если обнаружением конечных точек управляет EPP, задайте `destinationMode: passthrough`, чтобы напрямую передавать запросы выбранным EPP назначениям без сопоставления с локальными данными конечных точек рабочих нагрузок.

Например, автономная конфигурация agentgateway определяет синтетический сервис в `services`, а бэкенд маршрута ссылается на него как `default/my-model`.


{{% github-yaml url="https://raw.githubusercontent.com/agentgateway/agentgateway/v1.8.0/examples/llm-standalone-epp/config.yaml" %}}

См. [Пример agentgateway llm-standalone-epp](https://github.com/agentgateway/agentgateway/blob/v1.8.0/examples/llm-standalone-epp/README.md).

### Назначения с именами хостов {#hostname-destinations}

EPP возвращает выбранную конечную точку как `host:port` в заголовке `x-gateway-destination-endpoint`. Хост может быть IP-адресом или именем DNS, например `model-east.example.com:443`.

Имя хоста позволяет глобальному EPP направлять запросы общему шлюзу или облачному балансировщику в другом кластере.

Задайте `destinationMode`, чтобы определить допустимые назначения agentgateway.

| `destinationMode` | IP-адрес | Имя хоста DNS |
|-------------------|------------|--------------|
| `validated` (по умолчанию) | Принимается, если адрес соответствует конечной точке локального сервиса. | Отклоняется с `503`: имена хостов не могут соответствовать локальным конечным точкам. В журнале сообщается о необходимости режима `passthrough`. |
| `passthrough` | Принимается. | Принимается. Agentgateway разрешает имя через DNS. |

Оба режима отклоняют пути сокетов `unix:`. EPP не может направлять запросы локальному сокету.

Следующая конфигурация принимает назначения с именами хостов. Сам EPP также доступен по имени хоста.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
services:
- name: my-model
  namespace: default
  hostname: my-model
  vips: []
  ports:
    "8000": 8000
gateways:
  default:
    port: 4000
routes:
- name: standalone-epp
  matches:
  - path:
      pathPrefix: /v1/chat/completions
  backends:
  - service:
      name: default/my-model
      port: 8000
    policies:
      inferenceRouting:
        endpointPicker:
          host: epp.example.internal:9002
        destinationMode: passthrough
```

| Параметр | Описание |
|---------|-------------|
| `services` | Синтетический сервис, на который ссылается бэкенд маршрута. Реальную конечную точку выбирает EPP, поэтому сервис не перечисляет адреса. |
| `inferenceRouting.endpointPicker.host` | Адрес EPP в формате `host:port`. |
| `inferenceRouting.destinationMode` | Укажите `passthrough` (в нижнем регистре), чтобы принимать назначения с именами хостов. |

Проверьте конфигурацию перед запуском agentgateway.

```sh
agentgateway --validate-only -f config.yaml
```

Пример вывода:

```console
Configuration is valid!
```
