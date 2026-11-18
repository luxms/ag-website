agctl управляет ресурсами agentgateway и позволяет их просматривать

### Параметры {#options}

```
  -h, --help                help for agctl
  -k, --kubeconfig string   kubeconfig
```

### См. также {#see-also}

{{% conditional-text include-if="kubernetes" %}}* [agctl bug-report](../agctl-bug-report/)	 - Сбор ресурсов agentgateway, журналов и метрик в архив
{{% /conditional-text %}}* [agctl catalog](../agctl-catalog/)	 - Управление каталогами моделей
{{% conditional-text include-if="kubernetes" %}}* [agctl controller](../agctl-controller/)	 - Просмотр состояния и управление контроллером agentgateway
{{% /conditional-text %}}{{% conditional-text include-if="kubernetes" %}}* [agctl migrate](../agctl-migrate/)	 - Перенос ресурсов agentgateway на новые форматы конфигурации
{{% /conditional-text %}}* [agctl proxy](../agctl-proxy/)	 - Просмотр состояния и управление прокси agentgateway
{{% conditional-text include-if="standalone" %}}* [agctl standalone](../agctl-standalone/)	 - Управление agentgateway в автономном режиме
{{% /conditional-text %}}* [agctl version](../agctl-version/)	 - Вывод информации о версии agctl

