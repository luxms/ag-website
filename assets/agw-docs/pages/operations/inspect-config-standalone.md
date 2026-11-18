Просматривайте конфигурацию, загруженную автономным экземпляром agentgateway, с помощью `agctl proxy config`.

## Обзор {#about}

`agctl proxy config` читает данные административной конечной точки agentgateway `/config_dump` и показывает результат в виде структурированной таблицы, JSON или YAML. Используйте команду для проверки фактически загруженной конфигурации, особенно если изменение выглядит применённым, но прокси работает не так, как ожидалось.

Для автономного экземпляра agentgateway дамп конфигурации передаётся файлом. У `agctl proxy config` нет флага `--local`. Получите дамп с административного порта и передайте его в `agctl proxy config all --file <path>`.

`agctl proxy config` включает следующие подкоманды.

| Подкоманда | Результат |
| -- | -- |
| `agctl proxy config all` | Полная рабочая конфигурация: привязки, слушатели, маршруты, бэкенды, рабочие нагрузки, сервисы и политики. |
| `agctl proxy config backends` | Таблица бэкендов с состоянием конечных точек, числом запросов и задержками. Наиболее полезна в режиме Kubernetes, где список сервисов поступает через xDS. |

## Перед началом {#before-you-begin}

* [Установите agctl]({{< link-hextra path="/documentation/operations/agctl" >}}).
* Запустите экземпляр agentgateway локально, например по [руководству быстрого старта для обычного HTTP]({{< link-hextra path="/documentation/quickstart/non-agentic-http" >}}).

## Получение дампа конфигурации {#capture-the-config-dump}

Сохраните вывод административной конечной точки agentgateway `/config_dump` в файл.

```sh
curl -s http://127.0.0.1:15000/config_dump > /tmp/agw-dump.json
```

Если вы задали собственный административный адрес в конфигурации, замените `127.0.0.1:15000` настроенными хостом и портом.

## Просмотр полной конфигурации {#render-the-full-configuration}

Выведите дамп в формате YAML, который удобнее просматривать, чем JSON.

```sh
agctl proxy config all --file /tmp/agw-dump.json -o yaml
```

Пример вывода (сокращённый):

```yaml
backends:
- backend:
    host:
      name: default/default/bind/3000/listener0/default/httpbin/backend0
      namespace: ""
      target: 127.0.0.1:8000
binds:
- address: '[::]:3000'
  key: bind/3000
  listeners:
    default/default/bind/3000/listener0:
      gatewayName: default
      gatewayNamespace: default
      hostname: ""
      key: default/default/bind/3000/listener0
      listenerName: listener0
      protocol: HTTP
      routes:
        default/default/bind/3000/listener0/default/httpbin:
          backends:
          - backend: /default/default/bind/3000/listener0/default/httpbin/backend0
            weight: 1
          key: default/default/bind/3000/listener0/default/httpbin
          matches:
          - path:
              pathPrefix: /
          name: httpbin
          namespace: default
...
```

Вывод включает версию agentgateway, сведения о сборке и все загруженные `binds`, `listeners`, `routes`, `backends` и `policies`. Убедитесь по нему, что файл конфигурации загружен правильно.

## Другие форматы вывода {#use-other-output-formats}

`agctl proxy config all` принимает флаг `-o` со значениями `short` (по умолчанию), `json` и `yaml`. Форматы `short` и `json` возвращают полную конфигурацию с форматированием. Краткое табличное представление полной конфигурации отсутствует.

```sh
# Pretty-printed JSON
agctl proxy config all --file /tmp/agw-dump.json -o json

# YAML
agctl proxy config all --file /tmp/agw-dump.json -o yaml
```

## Передача вывода другим инструментам {#pipe-the-output-to-other-tools}

Передавайте JSON-вывод инструментам вроде `jq` для извлечения отдельных полей. Следующие примеры предполагают автономный запуск agentgateway с одной привязкой на порту `3000`.

```sh
# List route names
agctl proxy config all --file /tmp/agw-dump.json -o json | jq '.binds[].listeners[].routes[].name'

# Show only the backends
agctl proxy config all --file /tmp/agw-dump.json -o json | jq '.backends'
```

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
## Просмотр управляемых ресурсов с agctl {#agctl}

Чтобы вывести ресурсы конфигурации под управлением API ресурсов конфигурации, используйте `agctl standalone get`.

```sh
agctl standalone get all
agctl standalone get llm.model -o yaml
agctl standalone get traffic.route -o yaml
```

Вывод показывает сохранённые определения ресурсов. Он не содержит текущее состояние конечных точек или преобразованную конфигурацию из дампа. Состав ресурсов в выводе для каждого режима хранения см. в разделе [Поведение хранения]({{< link-hextra path="/documentation/operations/config-resources/#storage-behavior" >}}). Для проверки загруженной прокси конфигурации используйте инструкции получения дампа выше. Виды ресурсов см. в разделе [Управление ресурсами конфигурации]({{< link-hextra path="/documentation/operations/config-resources/#agctl" >}}).
{{< /version >}}
