---
title: Статическая конфигурация
weight: 10
description: "Настройте статические параметры, которые применяются при запуске."
---

Большинство настроек agentgateway обновляется динамически при изменении шлюзов, маршрутов, политик, бэкендов и других объектов.

Некоторые параметры задаются статически при запуске. Они находятся в разделе `config`.

Например, `config.customFunctions` позволяет определить многократно используемые выражения CEL.
Agentgateway регистрирует эти функции при запуске, поэтому после их изменения необходимо перезапустить процесс. Синтаксис и примеры см. в разделе
[Пользовательские функции CEL]({{< link-hextra path="/reference/cel/custom-functions/" >}}).

## Время завершения работы {#shutdown-drain}

Управляйте корректным завершением работы при получении SIGTERM с помощью `config.connectionMinTerminationDeadline` и `config.connectionTerminationDeadline`. До истечения минимального срока шлюз продолжает принимать новые соединения и просит клиентов закрыть существующие после текущего запроса. Затем шлюз закрывает слушатель и перестаёт принимать новые соединения. Существующие соединения могут завершиться до закрытия всех отслеживаемых соединений или истечения максимального срока.

```yaml
config:
  connectionMinTerminationDeadline: 10s
  connectionTerminationDeadline: 55s
```

| Поле | Описание |
| ----- | ----------- |
| `config.connectionMinTerminationDeadline` | Минимальное время приёма новых соединений после SIGTERM. По умолчанию `0s`: шлюз прекращает принимать новые соединения сразу после SIGTERM. Если значение превышает максимальный срок, шлюз использует максимальный срок для обоих параметров. |
| `config.connectionTerminationDeadline` | Максимальное общее время ожидания корректного закрытия соединений. Если не задано, шлюз использует значение переменной среды `TERMINATION_GRACE_PERIOD_SECONDS` за вычетом 5 секунд или 1 секунды, если значение переменной не превышает `10`. Если не задан ни один параметр, используется `5s`. |

Переменные среды `CONNECTION_MIN_TERMINATION_DEADLINE` и `CONNECTION_TERMINATION_DEADLINE` имеют приоритет над этими полями. Задавайте их как длительности, например `10s`.

## Ограничение времени хранения записей в кэше DNS {#dns-max-ttl}

{{< reuse "agw-docs/pages/setup/dns-max-ttl.md" >}}

## Схема файла статической конфигурации {#static-configuration-file-schema}

В следующей таблице приведена схема раздела `config` для статических параметров запуска. Полную схему динамической и статической конфигурации agentgateway см. в [справочной документации]({{< link-hextra path="/reference/configuration/schema/" >}}).

{{% github-table url="https://raw.githubusercontent.com/agentgateway/agentgateway/refs/tags/v1.8.0/schema/config.md"
   section="Configuration File Schema"
   exclude="^\\|.(gateways|routes|tcpRoutes|ui|binds|frontendPolicies|policies|services|workloads|backends|llm|mcp|routeGroups)"
   timeout="120s"
%}}
