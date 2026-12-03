Поручите настройку agentgateway ИИ-ассистенту для программирования. В этом руководстве вы установите навык: пакет инструкций, который объясняет ассистенту, например Claude Code или Codex, как устанавливать, настраивать и диагностировать agentgateway с учётом редакции и режима развёртывания. Маршрутизация трафика через agentgateway к бэкенду ИИ описана в других руководствах по быстрому старту.

После установки навыка ассистент читает актуальную общедоступную документацию, изучает вашу рабочую среду и проверяет запрошенное поведение.

{{% conditional-text include-if="standalone" %}}
**Целевая среда: автономная конфигурация OSS.** Запустите agentgateway на доступном хосте, виртуальной машине, сервере или в контейнерной среде. Подойдёт и ноутбук. Автономное развёртывание с Helm использует ту же модель конфигурации. Для работы с Gateway API и ресурсами под управлением контроллера см. [руководство по навыку для Kubernetes](/docs/kubernetes/latest/documentation/quickstart/ai-assistant/).
{{% /conditional-text %}}
{{% conditional-text include-if="kubernetes" %}}
**Целевая среда: контроллер OSS для Kubernetes и Gateway API.** Работайте в выбранном кластере через существующую систему управления на базе Helm или GitOps. Для развёртывания на хосте, в контейнере или с автономной конфигурацией через Helm см. [руководство по навыку для автономного режима](/docs/standalone/latest/documentation/quickstart/ai-assistant/).
{{% /conditional-text %}}

> [!NOTE]
> Эти навыки доступны в предварительном режиме. Проверьте сгенерированные изменения и испытайте их в своей среде. Чтобы настроить agentgateway самостоятельно, воспользуйтесь другими [руководствами по быстрому старту]({{< link-hextra path="/documentation/quickstart/" >}}).

## Зачем использовать навык? {#why-use-a-skill}

Навык задаёт воспроизводимую последовательность действий: определить тип развёртывания, найти применимую документацию, внести запрошенное изменение и проверить результат. Навык отличает подготовку конфигурации от фактического развёртывания и явно учитывает различия между возможностями OSS и Enterprise.

У навыка нет требования к конкретному выпуску шлюза или срока действия. Ассистент определяет версию в рабочей среде и выбирает подходящие документацию и схемы. Для нового выпуска шлюза не требуется новый выпуск навыка. Исходные материалы доступны в открытой документации и практических руководствах. Учётная запись Solo и внутренние инструменты поддержки не требуются. При желании используйте общедоступный [поиск по документации Solo](https://search.solo.io/).

Установка навыка добавляет инструкции для ассистента. Шлюз изменяется по вашему запросу с помощью имеющихся у ассистента инструментов и разрешений.

## Перед началом работы {#before-you-begin}

Используйте Claude Code, Codex или другой ассистент, который умеет загружать полный каталог с `SKILL.md`. Для настройки требуется доступ к файлам и командной оболочке выбранной среды, а также к общедоступной документации по HTTPS. Выберите провайдера и источник учётных данных. Не включайте секретные значения в запросы к ассистенту.

{{% conditional-text include-if="standalone" %}}
Определите целевой хост или контейнерную среду, способ доступа ассистента, систему управления существующей конфигурацией и сеть, из которой подключаются клиенты и браузер. Адреса API и веб-интерфейса должны быть доступны из этой сети. Для административного веб-интерфейса можно использовать защищённое имя хоста или разрешённый туннель. Открывать доступ из интернета не требуется.
{{% /conditional-text %}}
{{% conditional-text include-if="kubernetes" %}}
Определите контекст кластера, пространства имён шлюза и контроллера и существующую систему управления на базе Helm или GitOps. Подготовьте доступ к кластеру, `kubectl` и Helm. Учётные данные провайдера должны работать в рабочей нагрузке прокси. Учётные данные на рабочей станции оператора используются отдельно.
{{% /conditional-text %}}

## Установка и загрузка навыка {#install-and-load-the-skill}

Из каталога проекта установите выбранный навык с agentgateway.dev с помощью актуального LTS-выпуска Node.js. Проверьте изменения, предложенные программой установки. Команды используют текущее содержимое навыка с сайта. Обновлять номера версий навыка или шлюза не нужно. При работе над самим навыком его можно установить из [репозитория исходного кода](https://github.com/agentgateway/website/tree/main/skills).

{{< tabs >}}
{{< tab name="Claude Code" >}}
```sh
npx skills add https://agentgateway.dev --skill {{< param skillName >}} --agent claude-code
```
{{< /tab >}}
{{< tab name="Codex CLI" >}}
```sh
npx skills add https://agentgateway.dev --skill {{< param skillName >}} --agent codex
```
{{< /tab >}}
{{< tab name="Other assistants" >}}
Используйте идентификатор клиента из [программы установки навыков](https://github.com/vercel-labs/skills) или установите полный ZIP-архив в каталог навыков, указанный в документации клиента. Клиент должен загружать относительные ссылки и файл `SKILL.md`.
{{< /tab >}}
{{< /tabs >}}

Эти команды устанавливают навык в текущий проект. Добавьте `-g` только для личной установки, доступной во всех проектах. Codex использует каталог `.agents/skills`, который могут находить и другие совместимые ассистенты.

### Установка из ZIP-архива {#zip-alternative}

Скачайте [актуальный пакет {{< param skillName >}}]({{< param skillDownload >}}). [Контрольные суммы и отпечатки содержимого](/downloads/agent-skills/current/manifest.json) позволяют точно определить состав пакета без дат и номеров выпусков. Распакуйте весь каталог, включая `references/`, `scripts/` и `package.json`.

{{< tabs >}}
{{< tab name="Claude Code" >}}
```sh
mkdir -p .claude/skills
unzip -n "$HOME/Downloads/{{< param skillName >}}.zip" -d .claude/skills
```
{{< /tab >}}
{{< tab name="Codex CLI" >}}
```sh
mkdir -p .agents/skills
unzip -n "$HOME/Downloads/{{< param skillName >}}.zip" -d .agents/skills
```
{{< /tab >}}
{{< tab name="Other assistants" >}}
Скопируйте весь каталог `{{< param skillName >}}` в каталог навыков проекта, указанный в документации клиента. Для ручной распаковки Node.js не требуется.
{{< /tab >}}
{{< /tabs >}}

Чтобы обновить существующую установку, следуйте инструкциям ниже. Не объединяйте новые файлы с файлами прежней версии.

### Загрузка и проверка навыка {#load-and-check-the-skill}

Откройте ассистента в проекте и введите в строке запроса следующее:

{{< tabs >}}
{{< tab name="Claude Code" >}}
```text
/{{< param skillName >}} Identify your edition, deployment mode, content fingerprint, and documentation sources. Do not change the deployment yet.
```
{{< /tab >}}
{{< tab name="Codex CLI" >}}
```text
${{< param skillName >}} Identify your edition, deployment mode, content fingerprint, and documentation sources. Do not change the deployment yet.
```
{{< /tab >}}
{{< tab name="Other assistants" >}}
Выберите `{{< param skillName >}}` с помощью механизма навыков клиента и попросите его определить те же сведения.
{{< /tab >}}
{{< /tabs >}}

Если ассистент не находит навык, убедитесь, что файл `SKILL.md` находится непосредственно в каталоге навыка, и начните новый сеанс в проекте.

## Настройка первого провайдера {#set-up-your-first-provider}

Выберите провайдера. Ассистент должен выяснить недостающие сведения о целевой среде и провайдере, сохранить существующую конфигурацию, выполнить один запрос с ограниченным объёмом и сообщить проверенный эндпоинт API и защищённый способ доступа к веб-интерфейсу. Провайдер может взимать стандартную плату за тестовый запрос.

**OpenAI**

```text
Set up agentgateway in my selected deployment environment for OpenAI.
Use my chosen model and existing provider secret source; ask for either if missing.
Preserve the configuration owner. Verify a request through the gateway and show
me the reachable API endpoint, protected UI access path, and rollback commands.
```

**Gemini через Vertex AI**

```text
Connect Gemini through Google Cloud Vertex AI in my selected deployment environment.
Confirm the Google Cloud project, region/location, model, and workload identity or ADC.
Use Vertex AI authentication, rather than a Gemini Developer API key.
Verify a request from the actual gateway workload and show API and UI access details.
```

**Amazon Bedrock**

```text
Connect my Bedrock models in the selected deployment environment.
Confirm AWS region, model or inference-profile IDs, and the gateway's IAM identity.
Verify a request through the gateway and return the reachable API endpoint,
protected UI access path, and stop or rollback commands for these changes.
```

Если требуется только подготовка, начните с «Подготовь файлы, ничего не развёртывая и не запуская». Если нет доступа или учётных данных, ассистент должен выполнить независимые подготовительные действия и указать, какие проверки выполнить не удалось.

## Проверка версий и поведения {#check-versions-and-behavior}

Попросите ассистента определить фактическую версию шлюза до проверки конфигурации. В режиме контроллера он также проверяет развёрнутый контроллер, образы прокси и CRD. Навык не содержит сопровождаемого списка разрешённых выпусков. Он выбирает документацию и способы проверки по сведениям о рабочей среде и сохраняет существующую версию развёртывания.

Для необязательных вспомогательных утилит из пакета нужен Python 3.10 или новее. Утилиты проверяют целостность пакета и сведения о рабочей среде, классифицируют сохранённые ответы инструментов MCP и проверяют маскирование на контролируемых примерах. Результат может означать успех, ошибку или недостаточность данных. Определение версии и корректность YAML сами по себе не подтверждают, что развёртывание работоспособно.

## Собственные задачи {#continue-with-your-own-tasks}

**Раздельные идентификаторы пользователей и бюджеты**

```text
Give five agents separate identities and a $10 budget each per fixed 24-hour window.
Check what my edition and deployment mode can enforce. Verify independent accounting,
model prices, persistence, and a bounded enforcement test. Keep credentials out of chat.
If the requested dollar enforcement is unavailable, explain the gap before choosing an alternative.
```

Механизмы контроля затрат в автономном режиме и в режиме контроллера могут различаться. Квота токенов не устанавливает точный лимит в долларах. Из-за учёта после ответа и параллельных запросов порог может быть превышен. Прежде чем полагаться на ограничение, проверьте актуальную документацию о бюджетах для своего развёртывания.

**Идентификация по JWT и режим кода MCP**

```text
I want budgets tied to authenticated JWT identities and MCP code mode.
Check native OSS support for each requirement in this deployment. Distinguish
claim-keyed token limits from dollar enforcement. Keep implementation OSS and
explain any relevant Enterprise capability with a public source.
```

Уведомление о доступности функции в Enterprise носит информационный характер. Оно не меняет редакцию и не устанавливает лицензируемые компоненты. Навык проверяет каждую возможность отдельно. Некоторые функции JWT и MCP доступны вне Enterprise.

**Устранение неполадок**

```text
Requests through my gateway fail. Inspect the actual runtime and configuration,
identify the failed layer, make the smallest authorized correction, and verify it.
Preserve unrelated settings and report any remaining unrun checks.
```

## Обновление, удаление и передача навыка {#update-remove-or-share}

Если навык установлен из репозитория, проверьте установленные пакеты и обновите выбранный навык:

```sh
npx skills list --json
npx skills update {{< param skillName >}} --project
```

Сначала сохраните локальные изменения вне каталогов навыков, так как обновление может их заменить. После обновления начните новый сеанс ассистента. Для личной установки укажите `--global` вместо `--project`.

При ручной установке скачайте актуальный ZIP-архив, создайте резервную копию существующего каталога и замените каталог целиком. Прикладывайте отпечаток содержимого к отчётам об ошибках. Передав ZIP-архив другому человеку, вы предоставите те же проверенные инструкции без изменений в репозитории.

```sh
npx skills remove {{< param skillName >}}
```

Команда удаляет выбранный навык у всех клиентов проекта. При удалении для отдельного клиента каталог `.agents/skills` может сохраниться, поскольку его используют несколько клиентов. Удаление навыка не останавливает шлюз и не удаляет его конфигурацию, учётные данные, ресурсы или данные учёта.

Чтобы отправить отзыв, [создайте задачу в репозитории сайта](https://github.com/agentgateway/website/issues/new). Укажите отпечаток содержимого, сведения об ассистенте и рабочей среде, режим развёртывания, запрос без конфиденциальных данных и полученный результат. Не включайте в отчёт учётные данные и данные клиентов.
