## О методе {#about}

Метод аутентификации в бэкенде `copilot` отправляет токен GitHub Copilot и заголовки запроса, ожидаемые API Copilot. Agentgateway самостоятельно находит токен в переменной окружения или конфигурации, уже записанной инструментами GitHub Copilot и GitHub CLI на диск, поэтому учётные данные не появляются в файле конфигурации.

{{% version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" %}}
> [!IMPORTANT]
> Метод `copilot` доступен только в автономном исполняемом файле. Он читает токен из окружения процесса agentgateway, чему нет эквивалента в Kubernetes, поэтому поле отсутствует в пользовательских ресурсах.
{{% /version %}}

## Пример конфигурации {#configuration-example}

Метод `copilot` не принимает настроек. Запишите только его имя в виде строки, а не отображения.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 3000
routes:
- backends:
  - host: api.githubcopilot.com:443
    policies:
      backendAuth: copilot
```

> [!WARNING]
> Используйте `backendAuth: copilot`, а не `backendAuth: {copilot: {}}`. Это единственный метод, задаваемый простой строкой; форма отображения отклоняется при загрузке конфигурации.
>
> ```
> Error: routes[0]: data did not match any variant of untagged enum BackendAuthCompat
> ```

## Где agentgateway ищет токен {#where-agentgateway-finds-the-token}

Agentgateway проверяет следующие источники по порядку и останавливается на первом, вернувшем токен.

1. Переменная окружения `GH_COPILOT_TOKEN`.
2. Переменная окружения `COPILOT_GITHUB_TOKEN`.
3. Файл `github-copilot/hosts.json` в каталоге конфигурации, затем `github-copilot/apps.json`. Эти файлы записывают расширения GitHub Copilot для редакторов.
4. Файл `gh/hosts.yml` в каталоге конфигурации. [GitHub CLI](https://cli.github.com/) записывает его при выполнении `gh auth login`.

Каталог конфигурации определяется переменной `$XDG_CONFIG_HOME`, если она задана. Иначе используется `%APPDATA%` в Windows и `$HOME/.config` в остальных системах. Agentgateway читает запись `github.com` из каждого файла, поэтому токен хоста GitHub Enterprise не используется.

На практике рабочей станции, где уже используется GitHub Copilot или GitHub CLI, дополнительные настройки не нужны. Задайте `GH_COPILOT_TOKEN` при запуске agentgateway там, где нет ни того ни другого, например в контейнере.

```sh
export GH_COPILOT_TOKEN="<your-token>"
agentgateway -f config.yaml
```

> [!NOTE]
> Agentgateway не кеширует токен из файла, поскольку инструменты GitHub самостоятельно обновляют эти токены. Файл перечитывается при каждом запросе, поэтому обновлённый токен подхватывается без перезапуска.

## Что отправляет agentgateway {#what-agentgateway-sends}

Метод записывает токен в заголовок `Authorization` и добавляет заголовки, идентифицирующие вызывающую сторону для API Copilot.

| Заголовок | Значение |
| -- | -- |
| `authorization` | `Bearer`, за которым следует токен. |
| `content-type` | `application/json`. |
| `editor-version` | `agentgateway/`, за которым следует версия исполняемого файла. |
| `x-github-api-version` | Версия API Copilot, на которую рассчитан этот выпуск. |
| `x-initiator` | `agent`. |
| `x-interaction-type` | `conversation-agent`. |
| `openai-intent` | `conversation-agent`. |

> [!WARNING]
> Метод устанавливает `content-type` в `application/json` для каждого запроса, перезаписывая значение клиента. Не используйте метод на маршруте, передающем тело другого типа.

## Устранение неполадок {#troubleshoot}

Для загрузки конфигурации токен не нужен, поэтому `--validate-only` проходит и на хосте без токена. Его отсутствие обнаруживается при первом запросе с кодом `500`.

{{< version include-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
```
backend authentication failed: Copilot token not found; set GH_COPILOT_TOKEN or authenticate with GitHub Copilot/GitHub CLI
```
{{< /version >}}
{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
```
backend authentication failed
```

Журналы agentgateway содержат причину, например `Copilot token not found; set GH_COPILOT_TOKEN or authenticate with GitHub Copilot/GitHub CLI`.
{{< /version >}}

| Симптом | Причина |
| -- | -- |
| `Copilot token not found` в ответе или журналах agentgateway | Ни один из четырёх источников не вернул токен. Задайте `GH_COPILOT_TOKEN` или выполните `gh auth login`. В контейнере проверьте, что `HOME` или `XDG_CONFIG_HOME` указывает на каталог со смонтированной конфигурацией. |
| `data did not match any variant of untagged enum BackendAuthCompat` | В конфигурации используется форма отображения. Запишите `backendAuth: copilot`. |
| Бэкенд отклоняет токен, хотя agentgateway нашёл его. | Токен принадлежит учётной записи без подписки Copilot или получен через вход `gh` с недостаточными областями доступа. Проверьте токен отдельно перед отладкой маршрута. |
| Вышестоящий сервис отклоняет тело запроса. | Метод перезаписал `content-type` значением `application/json`. |
