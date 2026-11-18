Agentgateway работает в одном из двух режимов. **Автономный режим**, которому посвящена остальная часть этого раздела документации, запускает прокси agentgateway из файла конфигурации под вашим управлением. Режим **Kubernetes** добавляет плоскость управления, которая управляет прокси agentgateway через пользовательские ресурсы Kubernetes и Kubernetes Gateway API. Поэтому режим Kubernetes не относится к способам автономной установки и описан в отдельном разделе документации.

Сравнение режимов см. в разделе [Автономный режим и режим Kubernetes]({{< link-hextra path="/documentation/about/introduction/#standalone-vs-kubernetes-modes" >}}).

{{< cards >}}
  {{< card link="https://agentgateway.dev/docs/kubernetes/" title="Документация режима Kubernetes" description="Установите плоскость управления agentgateway и настройте её с помощью пользовательских ресурсов, совместимых с Gateway API." >}}
{{< /cards >}}
