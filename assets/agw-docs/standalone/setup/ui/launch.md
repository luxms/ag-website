## Обзор {#about}

Agentgateway предоставляет интерфейс на порту любого шлюза, указанного в разделе `ui` файла конфигурации. Сгенерированная конфигурация указывает шлюз `default`, поэтому интерфейс доступен на порту шлюза с первого запуска. При запуске agentgateway записывает адрес интерфейса в журнал — это самый быстрый способ найти его.

Копия веб-интерфейса также доступна через административный интерфейс, по умолчанию `localhost:15000`. Она предназначена для локальной работы, а административный адрес ограничен loopback, поэтому для доступа извне используйте шлюз. Подробнее см. [Интерфейс]({{< link-hextra path="/documentation/setup/ui/" >}}).

## Перед началом работы {#before-you-begin}

[Установите автономный agentgateway]({{< link-hextra path="/documentation/setup/install/" >}}) как исполняемый файл, контейнер Docker или Deployment Kubernetes через Helm.

## Открытие интерфейса {#open-admin-ui}

{{< tabs >}}
{{% tab name="Бинарный файл" %}}
1. Запустите agentgateway с файлом конфигурации.

   ```sh
   agentgateway -f config.yaml
   ```

   Agentgateway записывает адрес интерфейса в журнал.

   ```
   INFO app  serving UI at http://localhost:15000/ui
   ```

2. Откройте [http://localhost:15000/ui/](http://localhost:15000/ui/) в браузере.

   Интерфейс открывается на странице **Gateway Overview**, которая перечисляет доступные возможности (LLM, MCP и Traffic) и позволяет включить нужные.

   {{< reuse-image-light src="img/agentgateway-ui-landing.png" alt="Страница Gateway Overview интерфейса agentgateway со строками LLM, MCP и Traffic и группами Gateway, LLM, MCP, Traffic и Tools в боковой панели" >}}
   {{< reuse-image-dark srcDark="img/agentgateway-ui-landing-dark.png" alt="Страница Gateway Overview интерфейса agentgateway со строками LLM, MCP и Traffic и группами Gateway, LLM, MCP, Traffic и Tools в боковой панели" >}}

Если agentgateway запущен без аргументов, сгенерированная конфигурация подключает интерфейс к шлюзу `default`, поэтому он также доступен по адресу [http://localhost:4000/ui/](http://localhost:4000/ui/).
{{% /tab %}}
{{% tab name="Docker" %}}
Сгенерированная конфигурация, которую agentgateway записывает в подключённый каталог `/config`, подключает интерфейс к шлюзу `default`, поэтому он доступен на опубликованном порту шлюза.

1. Проверьте, где контейнер предоставляет интерфейс.

   ```sh
   docker logs <container-name> | grep "serving UI"
   ```

   Пример вывода:

   ```txt
   INFO app  serving UI at http://localhost:4000/ui
   ```

2. Откройте [http://localhost:4000/ui/](http://localhost:4000/ui/) в браузере.

Если вы подключили собственный файл конфигурации без раздела `ui`, веб-интерфейс доступен только через административный интерфейс, недоступный с хоста. Добавьте раздел `ui` с указанием шлюза. Подробнее см. [Доступ к интерфейсу в контейнере]({{< link-hextra path="/documentation/operations/debug/#docker-admin-addr" >}}).
{{% /tab %}}
{{% tab name="Helm" %}}
Чарт не создаёт Service для административного порта, поэтому доступ к интерфейсу осуществляется через перенаправление порта Deployment {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}. Для быстрого ознакомления этого достаточно. Чтобы обойтись без перенаправления порта, выделите интерфейсу шлюз.

1. Настройте перенаправление административного порта Deployment {{< reuse "agw-docs/standalone/helm-standalone-release.md" >}}.

   ```sh
   kubectl port-forward -n {{< reuse "agw-docs/snippets/namespace.md" >}} \
     deploy/{{< reuse "agw-docs/standalone/helm-standalone-release.md" >}} 15000:15000
   ```

2. Откройте в браузере путь `/ui`.

   ```sh
   open http://localhost:15000/ui
   ```

О размещении интерфейса на отдельном шлюзе и имени хоста вместо перенаправления порта см. [Размещение интерфейса на отдельном шлюзе]({{< link-hextra path="/documentation/setup/ui/gateway-ui/" >}}).
{{% /tab %}}
{{< /tabs >}}

## Обзор интерфейса {#tour}

Боковая панель делит интерфейс на пять разделов: **Gateway**, **LLM**, **MCP**, **Traffic** и **Tools**. Каждая страница перечисляет ресурсы конфигурации и позволяет добавлять, изменять или удалять их. Раздел **Gateway** содержит страницу **Home**, а **Tools** — страницы **CEL Playground**, **Raw Configuration** и **Settings**. Следующие примеры показывают конфигурацию с одним шлюзом, двумя маршрутами, моделью LLM и сервером MCP.

### Трафик {#tour-traffic}

Раздел **Traffic** содержит HTTP-шлюзы и маршруты для трафика, не относящегося к LLM или MCP.

* **Gateways**: показывает каждый шлюз с портом и протоколом. Нажмите **Add gateway**, чтобы открыть новый порт.

  {{< reuse-image src="img/ui-tour-traffic-gateways.png" srcDark="img/ui-tour-traffic-gateways-dark.png" alt="Страница Traffic Gateways с одним шлюзом default на порту 3000 и кнопкой Add gateway" >}}

* **Routes**: перечисляет все маршруты с их шлюзами, условиями совпадения пути и бэкендами. Маршрут с несколькими бэкендами распределяет трафик между ними по весам.

  {{< reuse-image src="img/ui-tour-traffic-routes.png" srcDark="img/ui-tour-traffic-routes-dark.png" alt="Страница Traffic Routes с двумя HTTP-маршрутами api-v2 и httpbin, их шлюзами, условиями совпадения пути и бэкендами" >}}

* **Route policies**: чтобы изменить бэкенд или политику маршрута, нажмите его значок **Edit route**. Панель **Edit route** показывает бэкенды, сводку **Route policies**, например CORS и ограничения частоты запросов{{< version include-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}, и YAML, получаемый в результате изменения{{< /version >}}. Нажмите **View diff**, чтобы сравнить изменение с текущей конфигурацией перед сохранением.

  {{< reuse-image src="img/ui-tour-route-policies.png" srcDark="img/ui-tour-route-policies-dark.png" alt="Панель Edit route с бэкендом типа host, строкой Backend policies, строкой Route policies для CORS и ограничений частоты запросов и кнопкой View diff" >}}

> [!NOTE]
> В автономном режиме политики маршрутов задаются на панели **Edit route**. Страница **Traffic** > **Policies** отсутствует в боковой панели. Эта страница только для чтения существует лишь для шлюзов, получающих конфигурацию от управляющей плоскости, например agentgateway в Kubernetes.

### LLM {#tour-llm}

Раздел **LLM** настраивает модели, которые могут запрашивать клиенты, и политики для всего трафика LLM.

* **Models**: перечисляет модели с провайдером и именем, используемым в запросе к нему. Нажмите значок воспроизведения, чтобы попробовать модель в **Chat Playground**.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} Для моделей с `llm.models[].displayName` интерфейс показывает отображаемое имя в списках и полях выбора. Шаблон сопоставления и сведения о маршрутизации остаются второстепенным текстом. Сопоставление по-прежнему использует `llm.models[].name`. Отображаемое имя задаётся в поле **Display name** при добавлении или редактировании модели.{{< /version >}}{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}} При добавлении виртуальной модели интерфейс выбирает первую модель списка в качестве первой цели.{{< /version >}}

  {{< reuse-image src="img/ui-tour-llm-models.png" srcDark="img/ui-tour-llm-models-dark.png" alt="Страница LLM Models с моделью gpt-4o-mini провайдера OpenAI и значками запуска, редактирования и удаления" >}}

* **Policies**: показывает каждый тип политики карточкой с отметкой **enabled** или **disabled**. Нажмите карточку, чтобы настроить политику для всего трафика LLM.

  {{< reuse-image src="img/ui-tour-llm-policies.png" srcDark="img/ui-tour-llm-policies-dark.png" alt="Страница LLM Policies с карточками политик CORS, API keys и JWT auth с отметками enabled или disabled" >}}

Раздел **LLM** также содержит страницы провайдеров, защитных механизмов, виртуальных ключей API, стоимости, аналитики и журналов. Подробнее см. [Быстрый старт с LLM]({{< link-hextra path="/documentation/quickstart/llm/" >}}).{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}} О замене значения виртуального ключа API см. [Ротация виртуального ключа]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/#rotate-a-virtual-key" >}}).{{< /version >}}

### MCP {#tour-mcp}

Раздел **MCP** настраивает серверы MCP за шлюзом и политики для трафика MCP.

* **Servers**: перечисляет серверы MCP с транспортом, конечной точкой и состоянием соединения. Сервер в состоянии **ready** подключён, и его инструменты доступны в **Tool Playground**.{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}} При прямом подключении сервера MCP к URL панель сервера также содержит поле **Backend policies**. Оно не отображается для сервера **Command Line** или сервера, ссылающегося на бэкенд. Сервер со ссылкой на бэкенд использует политики этого бэкенда.{{< /version >}}

  {{< reuse-image src="img/ui-tour-mcp-servers.png" srcDark="img/ui-tour-mcp-servers-dark.png" alt="Страница MCP Servers с одним сервером Streamable HTTP по имени time в состоянии ready" >}}

* **Policies**: показывает карточки типов политик MCP, включая аутентификацию MCP, авторизацию MCP и CORS. Нажмите карточку, чтобы настроить политику.

  {{< reuse-image src="img/ui-tour-mcp-policies.png" srcDark="img/ui-tour-mcp-policies-dark.png" alt="Страница MCP Policies с карточками политик MCP authentication, MCP authorization и CORS с отметками enabled или disabled" >}}

Подробнее см. [Быстрый старт с MCP]({{< link-hextra path="/documentation/quickstart/mcp/" >}}).

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
### Настройки {#tour-settings}

Страница **Settings** в разделе **Tools** содержит настройки всего шлюза. У неё две подстраницы, и [http://localhost:15000/ui/settings](http://localhost:15000/ui/settings) открывает первую.

* **UI**: выбирает **Public gateway**, который предоставляет веб-интерфейс в дополнение к административному интерфейсу. Здесь также показаны политики доступа: OIDC, JWT-аутентификация, ключи API и CORS. Интерфейс сохраняет эти настройки в разделе `ui` конфигурации. Подробнее см. [Размещение интерфейса на отдельном шлюзе]({{< link-hextra path="/documentation/setup/ui/gateway-ui/" >}}) и [Защита интерфейса]({{< link-hextra path="/documentation/setup/ui/secure-ui/" >}}).

  {{< reuse-image src="img/ui-tour-settings-ui.png" srcDark="img/ui-tour-settings-ui-dark.png" alt="Страница Settings UI со значением None в списке Public gateway и карточками политик доступа OIDC и JWT auth с отметками disabled" >}}

* **Observability**: показывает карточки **Tracing** и **Access logs**, настраивающие трассировку и журналы доступа для всего трафика. Интерфейс сохраняет настройки в `frontendPolicies.tracing` и `frontendPolicies.accessLog`. Подробнее см. [Журналы доступа]({{< link-hextra path="/documentation/observability/access-logs/view/" >}}) и [Трассировки]({{< link-hextra path="/documentation/observability/traces/" >}}).

  {{< reuse-image src="img/ui-tour-settings-observability.png" srcDark="img/ui-tour-settings-observability-dark.png" alt="Страница Settings Observability с карточками Tracing и Access logs, обе с отметкой disabled" >}}
{{< /version >}}

## Попробуйте интерфейс {#try-out-the-ui}

Используйте интерфейс для просмотра загруженной agentgateway конфигурации и управления доступными для редактирования ресурсами. В следующих руководствах agentgateway сначала настраивается через файл, после чего ту же конфигурацию можно открыть в интерфейсе и посмотреть её представление.

* [Быстрый старт с MCP]({{< link-hextra path="/documentation/quickstart/mcp/" >}}): подключение сервера MCP и проверка инструментов во встроенной площадке.
* [Быстрый старт с LLM]({{< link-hextra path="/documentation/quickstart/llm/" >}}): маршрутизация запросов провайдеру LLM и просмотр модели в интерфейсе.

{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
## Редактирование ресурса в YAML {#raw-mode}

Панели редактирования моделей, провайдеров, защитных механизмов, серверов MCP, шлюзов, слушателей, маршрутов, политик и виртуальных ключей API имеют режим **Raw**. Используйте его для задания поля, отсутствующего в форме, или вставки фрагмента конфигурации.

1. Откройте панель ресурса. Например, откройте **LLM** > **Virtual API Keys** и нажмите значок **Edit key** нужного ключа.
2. Нажмите значок **Raw** (`<>`) вверху панели.

   Панель показывает YAML только этого ресурса — ключа, модели, маршрута или политики, — а не остальной конфигурации. Раскройте **Help**, чтобы увидеть допустимые поля ресурса.

   ```yaml
   key: sk-custom-bob-0001
   metadata:
     name: bob-key
     user: bob
     group: sales
   ```

   {{< reuse-image src="img/ui-llm-key-raw.png" srcDark="img/ui-llm-key-raw-dark.png" alt="Панель Edit virtual key в режиме Raw с YAML виртуального ключа API bob-key" >}}

3. Отредактируйте YAML. Интерфейс проверяет каждое изменение по схеме конфигурации. Если оно недопустимо, панель показывает баннер **Invalid configuration** с первой ошибкой и блокирует сохранение. Например, если удалить поле `key` виртуального ключа API, баннер сообщает, что `key` обязателен.

   {{< reuse-image src="img/ui-llm-key-raw-invalid.png" srcDark="img/ui-llm-key-raw-invalid-dark.png" alt="Панель Edit virtual key в режиме Raw с баннером Invalid configuration, сообщением key: Required и отключённой кнопкой Save key" >}}

4. Необязательно: чтобы вернуться к форме, снова нажмите **Raw**. Форма сохраняет последнее допустимое изменение и отбрасывает недопустимый текст. Если форма не может показать значение, например поле без соответствующего элемента управления, панель остаётся в режиме Raw. Причина указана в подсказке значка **Raw**.
5. Нажмите кнопку сохранения, например **Save key**. Чтобы сначала проверить изменение, нажмите **View diff**.

Для работы со всей конфигурацией вместо одного ресурса откройте **Tools** > **Raw Configuration**. Страница показывает файл конфигурации как на диске, включая комментарии, и сохраняет введённый текст без изменений. В режиме хранения `hybrid` agentgateway считает файл доступным только для чтения, поэтому кнопка **Save** по умолчанию отключена. Вкладка **Database** перечисляет ресурсы, сохранённые интерфейсом в базе данных.
{{< /version >}}

## Сохранение изменений из интерфейса {#save-changes}

Возможность сохранения изменений через интерфейс зависит от режима хранения. При установке исполняемого файла или Docker интерфейс по умолчанию записывает изменения в файл конфигурации. При установке через Helm ConfigMap доступен только для чтения: сохранение завершается ошибкой, пока вы не переключите чарт в режим базы данных. Подробнее см. [Хранение конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}).

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
Интерфейс проверяет изменение перед записью файла конфигурации. Если оно недопустимо, сохранение завершается ошибкой, а файл остаётся прежним.

Обязательные поля отмечены звёздочкой (`*`). Большинство отметок берётся из схемы конфигурации. При добавлении ресурса интерфейс не включает поля, сохраняющие значения по умолчанию из схемы. Например, новая цель виртуальной модели не получает `weight: 1`, поскольку `1` — вес по умолчанию.

Если отредактировать файл вне интерфейса и agentgateway отклонит перезагрузку, интерфейс покажет баннер **Configuration reload failed**. Agentgateway продолжит работать с предыдущей допустимой конфигурацией. Интерфейс и `/api/config/effective` показывают файл на диске, включая отклонённое изменение. Для повторной загрузки исправьте файл и снова сохраните его.
{{< /version >}}

## Генерация настроек клиентов LLM {#client-setup}

В качестве примера настройки через интерфейс используйте страницу **LLM > Client Setup**. Она генерирует параметры подключения и фрагменты для curl, Claude Code, Claude Desktop, Codex CLI, OpenCode, Goose, Cursor, GitHub Copilot, {{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}Continue, {{< /version >}}Windsurf и SDK OpenAI для JavaScript и Python{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}. Страница также включает рецепт Pi, записывающий значения `baseUrl` и `apiKey` в `~/.pi/agent/models.json`{{< /version >}}.{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}} Рецепт Continue показывает запись модели для `~/.continue/config.yaml`. Остальная настройка описана в разделе [Continue]({{< link-hextra path="/integrations/llm/clients/continue/" >}}).{{< /version >}}

1. Настройте хотя бы одну модель LLM и, если шлюз требует аутентификацию клиента, [виртуальный ключ API]({{< link-hextra path="/documentation/llm/cost-controls/virtual-keys/" >}}).
2. Откройте страницу **LLM** > **Client Setup** в интерфейсе, например [http://localhost:15000/ui/llm/client-setup](http://localhost:15000/ui/llm/client-setup).
3. Проверьте **Gateway base URL** и выберите модель и виртуальный ключ API.
4. Выберите клиента в списке **Integration** и скопируйте сгенерированные настройки или фрагмент.

   {{< reuse-image src="img/ui-tour-client-setup.png" srcDark="img/ui-tour-client-setup-dark.png" alt="Страница LLM Client Setup с настройками подключения слева и сгенерированным фрагментом curl справа" >}}
{{< version exclude-if="1.6.x,1.5.x,1.4.x,1.3.x,1.2.x,1.1.x,1.0.x" >}}
   Например, выберите **Continue**, чтобы получить запись модели для `~/.continue/config.yaml`.

   {{< reuse-image src="img/ui-tour-client-setup-continue.png" srcDark="img/ui-tour-client-setup-continue-dark.png" alt="Страница LLM Client Setup с выбранной интеграцией Continue и сгенерированной записью модели для файла config.yaml Continue" >}}
{{< /version >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
Client Setup заполняет **Gateway base URL** по шлюзу, обслуживающему трафик LLM. Если тот же шлюз предоставляет интерфейс, Client Setup использует адрес из браузера: URL сохраняет хост, схему и порт обратного прокси перед agentgateway. Проверьте URL перед копированием фрагмента и измените его, если клиенты обращаются к agentgateway по другому адресу. Фрагменты отображаются только при заполненном **Gateway base URL**.
{{< /version >}}

Client Setup не создаёт маршрут, модель, политику аутентификации или учётные данные провайдера. Он генерирует клиентские значения из существующей конфигурации. Предварительные требования для отдельных клиентов см. в разделе [Клиенты LLM]({{< link-hextra path="/integrations/llm/clients/" >}}).

Выбранная модель появляется только в рецептах, принимающих параметр модели. Например, рецепт Claude Desktop выдаёт URL шлюза и ключ API, но не настраивает имя модели в Claude Desktop.{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}} Для модели с точными совпадениями заголовков Client Setup показывает обязательные заголовки в поле **Model** и добавляет их как строки `-H` во фрагмент curl.{{< /version >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
Для поиска пользовательского провайдера в [каталоге стоимости моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}) веб-интерфейс использует `custom.providerOverride`. Если поле не задано, он использует имя общего провайдера, на которого ссылается модель, либо `custom`. Этот поиск используется в **Client Setup**, **Chat Playground** и панели модели, например чтобы предложить названия моделей для модели с шаблоном подстановки.
{{< /version >}}

## Следующие шаги {#next-steps}

* [Разместите интерфейс на отдельном шлюзе]({{< link-hextra path="/documentation/setup/ui/gateway-ui/" >}}), чтобы трафик интерфейса и прокси использовал разные порты.
* [Защитите интерфейс]({{< link-hextra path="/documentation/setup/ui/secure-ui/" >}}) входом по OIDC.
* [Опубликуйте интерфейс]({{< link-hextra path="/documentation/setup/ui/expose-ui/" >}}) на собственном имени хоста с HTTPS.
* [Выберите место хранения конфигурации]({{< link-hextra path="/documentation/setup/storage/" >}}), чтобы интерфейс мог сохранять изменения.
