---
title: Площадка для тестирования CEL
weight: 1
description: Интерактивное тестирование выражений CEL в веб-интерфейсе agentgateway.
---

Вы можете проверять выражения CEL на встроенной площадке в веб-интерфейсе agentgateway. Она использует настоящую среду выполнения CEL из agentgateway, поэтому для тестирования доступны встроенные функции agentgateway и все [пользовательские функции]({{< link-hextra path="/reference/cel/custom-functions/" >}}), загруженные из вашей конфигурации.

Чтобы открыть площадку:

1. Запустите agentgateway.
   ```sh
   agentgateway -f config.yaml
   ```

2. Откройте [площадку CEL](http://localhost:15000/ui/cel/).

3. В поле **Expression** введите выражение CEL, которое хотите проверить.
4. В поле **Request Context YAML** измените пример контекста запроса, в котором вычисляется выражение CEL.
5. Для проверки выражения CEL нажмите **Evaluate**. На карточке **Result** появится значение, полученное при вычислении.

{{< reuse-image-light src="img/cel-playground.png" >}}
{{< reuse-image-dark srcDark="img/cel-playground-dark.png" >}}
