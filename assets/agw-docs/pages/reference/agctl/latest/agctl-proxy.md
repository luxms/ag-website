Просмотр состояния и управление прокси agentgateway

### Описание {#synopsis}

Просмотр состояния и управление прокси agentgateway через административный API.

### Параметры {#options}

```
  -h, --help   help for proxy
```

### Параметры, унаследованные от родительских команд {#options-inherited-from-parent-commands}

```
  -k, --kubeconfig string   kubeconfig
```

### См. также {#see-also}

* [agctl](../agctl/)	 - agctl управляет ресурсами agentgateway и позволяет их просматривать
{{% conditional-text include-if="kubernetes" %}}* [agctl proxy config](../agctl-proxy-config/)	 - Получение конфигурации agentgateway для ресурса
{{% /conditional-text %}}{{% conditional-text include-if="kubernetes" %}}* [agctl proxy log](../agctl-proxy-log/)	 - Получение или изменение уровней журналирования прокси
{{% /conditional-text %}}* [agctl proxy profile](../agctl-proxy-profile/)	 - Сбор профилей прокси agentgateway в формате pprof
* [agctl proxy trace](../agctl-proxy-trace/)	 - Трассировка запросов, обрабатываемых подом agentgateway или локальным экземпляром.

