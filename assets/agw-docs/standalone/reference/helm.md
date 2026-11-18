Ниже описаны параметры, которые можно задать для Helm-чарта `{{< reuse "agw-docs/standalone/helm-standalone-chart-name.md" >}}` для развёртывания agentgateway в автономном режиме в Kubernetes.

Инструкции по установке чарта приведены в разделе [Установка с помощью Helm]({{< link-hextra path="/documentation/setup/install/helm/" >}}).

> [!NOTE]
> Этот чарт развёртывает только автономный прокси agentgateway. Параметры чартов для развёртывания плоскости управления agentgateway и CRD режима Kubernetes приведены в [справочнике Helm для режима Kubernetes](https://agentgateway.dev/docs/kubernetes/main/reference/helm/).

## Загрузка Helm-чарта {#download}

Чтобы изучить поддерживаемые параметры, загрузите Helm-чарт.

1. Загрузите архив Helm-чарта на свой компьютер.

   ```sh
   helm pull {{< reuse "agw-docs/standalone/helm-standalone-chart-ref.md" >}} --version {{< reuse "agw-docs/versions/helm-version-flag.md" >}}
   ```

2. Извлеките файлы из загруженного архива.

   ```sh
   tar -xvf {{< reuse "agw-docs/standalone/helm-standalone-chart-name.md" >}}-{{< reuse "agw-docs/versions/helm-version-flag.md" >}}.tgz
   ```

3. Откройте файл параметров Helm.

   ```sh
   open {{< reuse "agw-docs/standalone/helm-standalone-chart-name.md" >}}/values.yaml
   ```
