Установите `agctl` — инструмент командной строки для просмотра состояния и отладки agentgateway{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}{{< conditional-text include-if="standalone" >}} и управления ресурсами автономной конфигурации, виртуальными ключами и записанным трафиком LLM{{< /conditional-text >}}{{< /version >}}.

## Обзор {#about}

`agctl` — интерфейс командной строки agentgateway. Используйте его для просмотра загруженной прокси конфигурации, подробной трассировки обрабатываемых запросов, {{< version exclude-if="1.3.x,1.2.x" >}}сбора профилей CPU и кучи, {{< /version >}}а также управления уровнями журналирования прокси и контроллера. CLI работает с agentgateway в Kubernetes и с автономным исполняемым файлом на рабочем компьютере.

`agctl` включает следующие подкоманды.

| Команда | Описание |
| -- | -- |
| `agctl proxy trace` | Записывает трассировку копии следующего запроса, обрабатываемого прокси agentgateway. По умолчанию показывает её в интерактивном текстовом терминальном интерфейсе (TUI). Также можно вывести JSON для передачи другим инструментам. |
| `agctl proxy config` | Получает загруженную прокси конфигурацию: привязки, слушатели, маршруты, бэкенды, рабочие нагрузки и сервисы. |
| `agctl proxy log` | Получает или меняет уровни журналирования работающего прокси agentgateway. |{{< version exclude-if="1.3.x,1.2.x" >}}
| `agctl proxy profile` | Собирает профиль CPU или кучи [pprof](https://github.com/google/pprof) прокси agentgateway и сохраняет в файл. |{{< /version >}}
| `agctl controller log` | Получает или меняет уровни журналирования работающего контроллера agentgateway. |{{< version include-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
| `agctl costs` | Управляет каталогами стоимости моделей для расчёта цены запросов LLM, включая импорт данных из поддерживаемых источников цен. |{{< /version >}}{{< version exclude-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
| `agctl catalog` | Управляет каталогами моделей для расчёта цены запросов LLM, включая импорт данных из поддерживаемых источников цен. |{{< /version >}}{{< version exclude-if="1.3.x,1.2.x,1.1.x,1.0.x,2.2.x" >}}
| `agctl migrate` | Переводит ресурсы agentgateway в новые форматы конфигурации. |{{< /version >}}{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}{{< conditional-text include-if="standalone" >}}
| `agctl standalone` | Управляет ресурсами конфигурации, виртуальными ключами, бюджетами и записанным трафиком LLM автономного agentgateway. Подробнее см. [Управление автономным agentgateway](#standalone). |{{< /conditional-text >}}{{< /version >}}
| `agctl version` | Выводит сведения о версии CLI `agctl`. |{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}{{< conditional-text include-if="kubernetes" >}}
| `agctl bug-report` | Собирает ресурсы, журналы и метрики agentgateway из кластера в архив для отчёта об ошибке. Значения секретов маскируются. |{{< /conditional-text >}}{{< /version >}}
| `agctl completion` | Включает автодополнение оболочки `bash`, `zsh`, `fish` или `powershell`. |

Полный список подкоманд и флагов см. в [справочнике CLI `agctl`]({{< link-hextra path="/reference/agctl/" >}}).

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
{{< conditional-text include-if="standalone" >}}
### Управление автономным agentgateway {#standalone}

Используйте `agctl standalone` для управления agentgateway, запущенным как исполняемый файл, в Docker или через автономный чарт Helm. Команды вызывают API конфигурации и наблюдаемости шлюза. Они не управляют ресурсами Kubernetes Gateway API.

| Команда | Описание |
| -- | -- |
| `agctl standalone get` | Выводит ресурсы конфигурации или сведения о ресурсе по имени либо идентификатору. |
| `agctl standalone apply` | Создаёт или обновляет ресурсы по документам YAML или JSON. |
| `agctl standalone delete` | Удаляет ресурс конфигурации. |
| `agctl standalone keys` | Выводит виртуальные ключи LLM. Для создания ключа используйте `agctl standalone keys create`. |
| `agctl standalone budgets` | Проверяет использование бюджетов в долларах и токенах для отдельных ключей. |
| `agctl standalone logs` | Запрашивает журналы запросов LLM из базы данных agentgateway или отслеживает новые записи. |
| `agctl standalone analytics` | Выводит сводку записанных запросов, токенов, стоимости и производительности. |

Для начала [подключите agctl к шлюзу]({{< link-hextra path="/documentation/operations/config-resources/#connect" >}}). Затем [управляйте виртуальными ключами]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/#agctl" >}}) или [просматривайте журналы запросов]({{< link-hextra path="/documentation/observability/access-logs/view/#cli" >}}).

> [!NOTE]
> Команда `agctl standalone logs` читает запросы LLM из базы данных. Для изменения уровня журналирования работающего прокси используйте `agctl proxy log`.
{{< /conditional-text >}}
{{< /version >}}

## Перед началом {#before-you-begin}

Убедитесь, что установлен [Graphviz](https://graphviz.org/download/), если планируете исследовать профили с помощью `agctl`.

Для сборки `agctl` из исходного кода также установите [Go](https://go.dev/doc/install) версии 1.22 или новее и [Git](https://git-scm.com/downloads).

## Установка agctl {#install-agctl}

Скачайте исполняемый файл `agctl` для своей платформы со [страницы релизов](https://github.com/agentgateway/agentgateway/releases) или соберите его из исходного кода.

{{< tabs >}}
{{% tab name="Linux" %}}

Скачайте готовый исполняемый файл:

```sh
curl -fsSL https://github.com/agentgateway/agentgateway/releases/latest/download/agctl-linux-amd64 -o agctl
chmod +x agctl
sudo mv agctl /usr/local/bin/agctl
```

{{% /tab %}}
{{% tab name="macOS" %}}

Скачайте готовый исполняемый файл:

```sh
# Intel
curl -fsSL https://github.com/agentgateway/agentgateway/releases/latest/download/agctl-darwin-amd64 -o agctl

# Apple Silicon
curl -fsSL https://github.com/agentgateway/agentgateway/releases/latest/download/agctl-darwin-arm64 -o agctl

chmod +x agctl
sudo mv agctl /usr/local/bin/agctl
```

{{% /tab %}}
{{% tab name="Windows" %}}

Скачайте `agctl-windows-amd64.exe` со [страницы релизов](https://github.com/agentgateway/agentgateway/releases) и добавьте его в `PATH`.

{{% /tab %}}
{{% tab name="Сборка из исходного кода" %}}

1. Клонируйте репозиторий agentgateway.

   ```sh
   git clone https://github.com/agentgateway/agentgateway.git
   cd agentgateway
   ```

2. Соберите и установите `agctl` в каталог `GOBIN`.

   ```sh
   go install ./controller/cmd/agctl
   ```

   По умолчанию `go install` размещает исполняемый файл в `$(go env GOBIN)` или `$(go env GOPATH)/bin`, если `GOBIN` не задан. Убедитесь, что каталог включён в `PATH`.

   ```sh
   export PATH="$(go env GOPATH)/bin:$PATH"
   ```

{{% /tab %}}
{{< /tabs >}}

## Проверка установки {#verify-the-installation}

```sh
agctl --help
```

Пример вывода:

```
agctl controls and inspects Agentgateway resources

Usage:
  agctl [command]

Available Commands:
  completion  Generate the autocompletion script for the specified shell
  controller  Inspect and manage the Agentgateway controller
  help        Help about any command
  proxy       Inspect and manage the Agentgateway proxy
  version     Print agctl version information

Flags:
  -h, --help                help for agctl
  -k, --kubeconfig string   kubeconfig

Use "agctl [command] --help" for more information about a command.
```

## Автодополнение оболочки {#enable-shell-completion}

`agctl` включает скрипт автодополнения для `bash`, `zsh`, `fish` и `powershell`. Подключите скрипт своей оболочки для дополнения подкоманд, флагов и имён ресурсов клавишей Tab.

{{< tabs >}}
{{% tab name="zsh" %}}
Добавьте скрипт автодополнения в каталог из `$fpath`. Следующий пример создаёт каталог и записывает в него скрипт.

```sh
mkdir -p ~/.zsh/completions
agctl completion zsh > ~/.zsh/completions/_agctl
```

Добавьте каталог в `$fpath` и загрузите автодополнение в `~/.zshrc`.

```sh
fpath=(~/.zsh/completions $fpath)
autoload -U compinit && compinit
```
{{% /tab %}}
{{% tab name="bash" %}}
Подключите скрипт в `~/.bashrc`.

```sh
echo 'source <(agctl completion bash)' >> ~/.bashrc
```
{{% /tab %}}
{{% tab name="fish" %}}
```sh
agctl completion fish > ~/.config/fish/completions/agctl.fish
```
{{% /tab %}}
{{% tab name="powershell" %}}
```powershell
agctl completion powershell | Out-String | Invoke-Expression
```
{{% /tab %}}
{{< /tabs >}}

## Обновление agctl {#upgrade-agctl}

Для обновления `agctl` замените исполняемый файл новой версией по инструкциям установки.

Если вы собирали из исходного кода, получите последние изменения и повторите сборку.

```sh
cd agentgateway
git pull
go install ./controller/cmd/agctl
```

Проверьте новую версию.

```sh
agctl --help
```

> [!NOTE]
> Используйте версию `agctl`, совпадающую с версией agentgateway в кластере. Небольшие расхождения в пределах минорных версий обычно допустимы, но совместимость между мажорными версиями не гарантируется.

## Удаление agctl {#uninstall-agctl}

Для удаления `agctl` удалите исполняемый файл из системы. Например:

```sh
# If installed to /usr/local/bin
sudo rm /usr/local/bin/agctl

# If installed via GOBIN
rm "$(go env GOPATH)/bin/agctl"
```
