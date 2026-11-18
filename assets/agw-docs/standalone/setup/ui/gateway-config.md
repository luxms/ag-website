Добавьте в конфигурацию второй шлюз и укажите его в разделе `ui`. Конфигурация одинакова при любом способе установки, поскольку все три способа читают один и тот же файл. Отличается только доставка файла прокси.

{{< tabs >}}
{{% tab name="Бинарный файл" %}}
1. Добавьте шлюз для интерфейса в файл конфигурации и укажите его в разделе `ui`. В следующем примере трафик прокси обслуживается на порту `4000` шлюза `default`, а интерфейс — на порту `4001` шлюза `ui-gateway`.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 4000
     ui-gateway:
       port: 4001
   ui:
     gateways: [ui-gateway]
   routes:
   - matches:
     - path:
         pathPrefix: /
     backends:
     - host: httpbin.org:80
   ```

2. Запустите agentgateway с обновлённой конфигурацией.

   ```sh
   agentgateway -f config.yaml
   ```

   Agentgateway записывает адрес шлюза UI в журнал.

   ```txt
   INFO app  serving UI at http://localhost:4001/ui
   ```

3. Убедитесь, что интерфейс отвечает на собственном порту.

   ```sh
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4001/ui
   ```

   Пример вывода:

   ```txt
   200
   ```

4. Убедитесь, что интерфейс больше не отвечает на порту прокси. Код ответа зависит от того, как маршрут обрабатывает путь `/ui`. В этом примере запрос доходит до httpbin, который возвращает `404`.

   ```sh
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4000/ui
   ```

   Пример вывода:

   ```txt
   404
   ```
{{% /tab %}}
{{% tab name="Docker" %}}
Контейнер должен опубликовать новый порт интерфейса, поэтому изменение требует перезапуска контейнера, хотя agentgateway перезагружает разделы `gateways` и `ui` без перезапуска.

1. Добавьте шлюз для интерфейса в подключаемый файл конфигурации и укажите его в разделе `ui`. В следующем примере трафик прокси обслуживается на порту `4000` шлюза `default`, а интерфейс — на порту `4001` шлюза `ui-gateway`.

   ```yaml
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 4000
     ui-gateway:
       port: 4001
   ui:
     gateways: [ui-gateway]
   routes:
   - matches:
     - path:
         pathPrefix: /
     backends:
     - host: httpbin.org:80
   ```

2. Удалите работающий контейнер.

   ```sh
   docker rm -f agentgateway
   ```

3. Запустите контейнер снова, опубликовав порт прокси и новый порт интерфейса.

   ```sh
   docker run -d \
     --name agentgateway \
     --user "$(id -u):$(id -g)" \
     -v "$PWD/config.yaml:/config.yaml" \
     -p 4000:4000 -p 4001:4001 \
     {{< reuse "agw-docs/standalone/image-ref.md" >}}:{{< reuse "agw-docs/versions/image-tag.md" >}} \
     -f /config.yaml
   ```

   > [!NOTE]
   > Если вы использовали вариант **Подключение каталога** из раздела [Установка в Docker]({{< link-hextra path="/documentation/setup/install/docker/" >}}), отредактируйте `config.yaml` внутри подключённого каталога. Сохраните подключение `-v "$PWD/agentgateway-config:/config"` без параметра `-f` вместо подключения файла из этого примера.

4. Проверьте адрес шлюза UI в журналах контейнера.

   ```sh
   docker logs agentgateway | grep "serving UI"
   ```

   Пример вывода:

   ```txt
   INFO app  serving UI at http://localhost:4001/ui
   ```

5. Убедитесь, что интерфейс отвечает на собственном порту.

   ```sh
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4001/ui
   ```

   Пример вывода:

   ```txt
   200
   ```

6. Убедитесь, что интерфейс больше не отвечает на порту прокси, а прокси продолжает обслуживать ваш маршрут. Код ответа для `/ui` зависит от обработки этого пути маршрутом. В этом примере запрос доходит до httpbin, который возвращает `404`.

   ```sh
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4000/ui
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4000/get
   ```

   Пример вывода:

   ```txt
   404
   200
   ```
{{% /tab %}}
{{% tab name="Helm" %}}
1. Добавьте шлюз `ui-gateway` в файл значений Helm и укажите его в разделе `ui`. В следующем примере трафик прокси, например маршруты httpbin, обслуживается на порту `4000` шлюза по умолчанию, а интерфейс — на порту `4001` шлюза `ui-gateway`.

   ```yaml
   cat <<'EOF' > values.yaml
   config:
     gateways:
       default:
         port: 4000
       ui-gateway:
         port: 4001
     ui:
       gateways: [ui-gateway]
     routes:
     - matches:
       - path:
           pathPrefix: /
       backends:
       - host: httpbin.httpbin.svc.cluster.local:8000
   EOF
   ```

2. Обновите релиз с вашим файлом значений.

   {{< reuse "agw-docs/standalone/helm-upgrade-command.md" >}}

3. Убедитесь, что интерфейс больше не отвечает на порту прокси.

   1. Настройте перенаправление порта 4000 Deployment agentgateway для трафика прокси.

      ```sh
      kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
        deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 4000:4000
      ```

   2. Отправьте запрос по пути `/ui`. Убедитесь, что он завершается ошибкой, поскольку порт `4000` теперь обслуживает только ваши маршруты.

      ```sh
      curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4000/ui
      ```

      Пример вывода:

      ```txt
      503
      ```

4. Убедитесь, что интерфейс отвечает на собственном порту.

   1. Настройте перенаправление порта 4001 Deployment agentgateway для трафика интерфейса.

      ```sh
      kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
        deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 4001:4001
      ```

   2. Отправьте запрос по пути `/ui`. Убедитесь, что он возвращает код успешного выполнения `200`.

      ```sh
      curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4001/ui
      ```

      Пример вывода:

      ```txt
      200
      ```

О доступе к порту интерфейса извне кластера без перенаправления порта см. [Публикация интерфейса]({{< link-hextra path="/documentation/setup/ui/expose-ui/" >}}).
{{% /tab %}}
{{< /tabs >}}
