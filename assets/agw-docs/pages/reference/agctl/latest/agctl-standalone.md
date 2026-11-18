Управление agentgateway в автономном режиме

### Описание {#synopsis}

Управление ресурсами конфигурации через административный API автономного экземпляра agentgateway.

Адрес шлюза берётся из --gateway, --address, $AGCTL_STANDALONE_ADDRESS,
настроек текущего шлюза в файле конфигурации или http://localhost:15000 — в указанном порядке.

Файл конфигурации читается из $AGCTL_CONFIG или из agctl/config.yaml в
каталоге настроек пользователя (обычно ~/.config/agctl/config.yaml). Шлюзы могут
выполнять аутентификацию через плагин учётных данных kubectl с использованием схемы exec из kubeconfig:

  current: prod
  gateways:
    local:
      url: http://localhost:15000
    prod:
      url: https://agw.example.com
      exec:
        command: kubectl
        args: [oidc-login, get-token, --oidc-issuer-url=https://issuer.example.com, --oidc-client-id=agctl]

### Примеры {#examples}

```
  agctl standalone get llm.models
  agctl standalone get all -o yaml
  agctl standalone apply -f resources.yaml
  agctl standalone delete llm.models my-model
  agctl standalone --gateway prod get all
```

### Параметры {#options}

```
      --address string   Standalone agentgateway admin address
      --gateway string   Gateway name from the config file
  -h, --help             help for standalone
```

### Параметры, унаследованные от родительских команд {#options-inherited-from-parent-commands}

```
  -k, --kubeconfig string   kubeconfig
```

### См. также {#see-also}

* [agctl](../agctl/)	 - agctl управляет ресурсами agentgateway и позволяет их просматривать
* [agctl standalone analytics](../agctl-standalone-analytics/)	 - Сводные данные о количестве запросов, токенах, стоимости и задержке
* [agctl standalone apply](../agctl-standalone-apply/)	 - Применение ресурсов из YAML или JSON
* [agctl standalone budgets](../agctl-standalone-budgets/)	 - Просмотр использования бюджета ключа API
* [agctl standalone delete](../agctl-standalone-delete/)	 - Удаление ресурса
* [agctl standalone get](../agctl-standalone-get/)	 - Просмотр одного или нескольких ресурсов
* [agctl standalone keys](../agctl-standalone-keys/)	 - Просмотр и создание ключей API для LLM
* [agctl standalone logs](../agctl-standalone-logs/)	 - Просмотр журналов запросов

