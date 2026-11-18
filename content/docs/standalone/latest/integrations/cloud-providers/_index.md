---
title: Облачные провайдеры
weight: 10
description: Запускайте agentgateway в AWS, Google Cloud или Azure и проходите аутентификацию в управляемых сервисах моделей каждого провайдера.
aliases:
  - platforms/
---

У всех облачных провайдеров agentgateway запускает тот же прокси и читает тот же файл конфигурации, поэтому [способы установки]({{< link-hextra path="/documentation/setup/install/" >}}) при переходе в облако не меняются. Меняется окружение: среда выполнения контейнеров, запускающая процесс, способ получения идентичности и источник файла конфигурации.

Руководства этого раздела описывают особенности облачных провайдеров. Каждое показывает конфигурацию agentgateway с собственной системой идентификации провайдера, позволяющую обращаться к его управляемому сервису моделей без ключа API в файле конфигурации.

| Провайдер | Среды выполнения контейнеров | Идентичность для доступа к моделям |
| --- | --- | --- |
| [AWS]({{< link-hextra path="/integrations/cloud-providers/aws/" >}}) | Amazon ECS, Amazon EKS | Роль задачи IAM или профиль экземпляра, подпись SigV4 |
| [Google Cloud]({{< link-hextra path="/integrations/cloud-providers/gcp/" >}}) | Cloud Run, GKE | Сервисная учётная запись через Application Default Credentials |
| [Azure]({{< link-hextra path="/integrations/cloud-providers/azure/" >}}) | Azure Container Apps, AKS | Управляемая идентичность или идентичность рабочей нагрузки через Entra ID |

## Kubernetes у облачного провайдера {#kubernetes-on-a-cloud-provider}

Для agentgateway Amazon EKS, GKE и AKS — обычные дистрибутивы Kubernetes. Во всех трёх доступны два варианта.

* Запустите agentgateway в автономном режиме как Kubernetes Deployment с помощью [Helm-чарта]({{< link-hextra path="/documentation/setup/install/helm/" >}}). Источником истины служит файл конфигурации, представленный в ConfigMap.
* Запустите [плоскость управления Kubernetes]({{< link-hextra path="/documentation/setup/install/kubernetes/" >}}), которая управляет прокси agentgateway через пользовательские ресурсы Kubernetes и Kubernetes Gateway API.

Настройки идентификации из руководств облачных провайдеров применимы к обоим вариантам.
