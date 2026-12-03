|Поле|Тип|Описание|
|-|-|-|
|`config`|object|config задаёт настройки верхнего уровня для DNS, администрирования, сети, наблюдаемости и управления сеансами.<br>В отличие от других разделов, они применяются только при запуске, кроме modelCatalog и<br>standardAttributes, которые перезагружаются динамически.|
|`config.enableIpv6`|boolean|Включает разрешение адресов IPv6 и привязку к ним. По умолчанию true.|
|`config.dns`|object|Настройки DNS-резолвера.|
|`config.dns.lookupFamily`|enum|Определяет семейства IP-адресов, которые DNS-резолвер запрашивает для<br>соединений с бэкендами.<br>Допустимые значения: All, Auto, V4Preferred, V4Only, V6Only.<br>По умолчанию Auto (только IPv4, если enableIpv6 — false; оба семейства, если true).|
|`config.dns.edns0`|boolean|Включает EDNS0 (Extension Mechanisms for DNS) в резолвере.<br>При значении `None` сохраняется системная настройка резолвера.<br>Также задаётся переменной окружения `DNS_EDNS0`.|
|`config.dns.maxTtl`|string|Максимальный интервал между обновлениями DNS независимо от TTL, возвращаемого сервером.<br>Полезен, когда IP-адреса бэкендов меняются быстрее, чем истекает объявленный TTL. Нулевое значение отключает кэширование.|
|`config.localXdsPath`|string|Локальный путь XDS. Если не задан, используется текущий файл конфигурации.|
|`config.modelCatalog`|[]object|Источники каталога стоимости моделей; записи объединяются по порядку, более поздние имеют приоритет.|
|`config.modelCatalog[].file`|string|Путь к файлу на диске с каталогом стоимости моделей.|
|`config.modelCatalog[].inline`|object|Каталог стоимости моделей, заданный непосредственно структурированными данными.|
|`config.modelCatalog[].inline.metadata`|object|Идентифицирует сгенерированный базовый каталог и время последнего изменения его содержимого.|
|`config.modelCatalog[].inline.metadata.source`|string|Устаревшее поле происхождения данных, сохранённое для совместимости с ранее сгенерированными каталогами.|
|`config.modelCatalog[].inline.metadata.generatedAt`|string|Время последнего изменения содержимого сгенерированного каталога.|
|`config.modelCatalog[].inline.providers`|object|Сопоставление имени провайдера с поддерживаемыми моделями и их стоимостью.|
|`config.modelCatalog[].inline.providers.*.models`|object|Сопоставление идентификатора модели с её тарифами и уровнями цен.|
|`config.modelCatalog[].inline.providers.*.models.*.name`|string|Отображаемое имя, понятное пользователю.|
|`config.modelCatalog[].inline.providers.*.models.*.status`|string|Стадия жизненного цикла (alpha, beta, deprecated); отсутствие означает общую доступность.|
|`config.modelCatalog[].inline.providers.*.models.*.released`|string|Дата выпуска в формате YYYY-MM-DD или YYYY-MM.|
|`config.modelCatalog[].inline.providers.*.models.*.endpoints`|[]string|Клиентские конечные точки, обслуживаемые моделью; отсутствие значения означает чат-модель.|
|`config.modelCatalog[].inline.providers.*.models.*.rates`|object|Базовые тарифы для этой модели.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.input`|string|Стоимость 1 млн входных токенов (промпта).|
|`config.modelCatalog[].inline.providers.*.models.*.rates.output`|string|Стоимость 1 млн выходных токенов (ответа).|
|`config.modelCatalog[].inline.providers.*.models.*.rates.cacheRead`|string|Стоимость 1 млн токенов, прочитанных из кеша.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.cacheWrite`|string|Стоимость 1 млн токенов, записанных в кеш.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.cacheWriteDetails`|object|Стоимость 1 млн токенов, записанных в кеш, по нестандартному TTL (`1h`, `12h`). Для неуказанных TTL используется cacheWrite.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.reasoning`|string|Стоимость 1 млн токенов рассуждения. Если не задана, используется тариф выходных токенов.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.inputAudio`|string|Стоимость 1 млн входных аудиотокенов. Если не задана, используется тариф входных токенов.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.outputAudio`|string|Стоимость 1 млн выходных аудиотокенов. Если не задана, используется тариф выходных токенов.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.perPage`|string|Стоимость страницы для моделей обработки документов и OCR.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.perAudioMinute`|string|Стоимость минуты входного аудио для моделей с оплатой по длительности (например, `whisper-1`).|
|`config.modelCatalog[].inline.providers.*.models.*.tiers`|[]object|Правила тарификации, упорядоченные по возрастанию порога контекста внутри каждого уровня обслуживания.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].contextOver`|integer|Порог числа токенов контекста, при превышении которого применяется правило. По умолчанию ноль.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].serviceTier`|enum|Нормализованный уровень обслуживания; отсутствие значения соответствует любому уровню.<br>Возможные значения: `standard`, `flex`, `priority`, `reserved`, `ultrafast`, `fast`.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates`|object|Тарифы этого уровня, применяемые поверх базовых тарифов модели.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.input`|string|Стоимость 1 млн входных токенов (промпта).|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.output`|string|Стоимость 1 млн выходных токенов (ответа).|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.cacheRead`|string|Стоимость 1 млн токенов, прочитанных из кеша.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.cacheWrite`|string|Стоимость 1 млн токенов, записанных в кеш.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.cacheWriteDetails`|object|Стоимость 1 млн токенов, записанных в кеш, по нестандартному TTL (`1h`, `12h`). Для неуказанных TTL используется cacheWrite.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.reasoning`|string|Стоимость 1 млн токенов рассуждения. Если не задана, используется тариф выходных токенов.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.inputAudio`|string|Стоимость 1 млн входных аудиотокенов. Если не задана, используется тариф входных токенов.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.outputAudio`|string|Стоимость 1 млн выходных аудиотокенов. Если не задана, используется тариф выходных токенов.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.perPage`|string|Стоимость страницы для моделей обработки документов и OCR.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.perAudioMinute`|string|Стоимость минуты входного аудио для моделей с оплатой по длительности (например, `whisper-1`).|
|`config.modelCatalog[].inline.providers.*.models.*.tags`|[]string|Произвольные теги возможностей и маршрутизации модели.|
|`config.modelCatalog[].inline.providers.*.models.*.limits`|object|Ограничения числа токенов.|
|`config.modelCatalog[].inline.providers.*.models.*.limits.context`|integer|Общее контекстное окно для входных и выходных данных.|
|`config.modelCatalog[].inline.providers.*.models.*.limits.input`|integer|Максимальное число входных токенов, если оно меньше допустимого контекстным окном.|
|`config.modelCatalog[].inline.providers.*.models.*.limits.output`|integer|Максимальное число выходных токенов.|
|`config.modelCatalog[].inline.providers.*.models.*.modalities`|object|Поддерживаемые модальности входных и выходных данных.|
|`config.modelCatalog[].inline.providers.*.models.*.modalities.input`|[]string|Модальности входных данных, например text, image, pdf, audio или video.|
|`config.modelCatalog[].inline.providers.*.models.*.modalities.output`|[]string|Модальности выходных данных, например text, image, audio или video.|
|`config.modelCatalog[].inline.providers.*.models.*.capabilities`|object|Поддерживаемые возможности. Для отсутствующих полей поддержка неизвестна.|
|`config.modelCatalog[].inline.providers.*.models.*.capabilities.reasoning`|boolean|Поддерживает ли модель рассуждение.|
|`config.modelCatalog[].inline.providers.*.models.*.capabilities.structuredOutput`|boolean|Поддерживает ли модель структурированные ответы по JSON Schema.|
|`config.modelCatalog[].inline.providers.*.models.*.capabilities.toolCall`|boolean|Поддерживает ли модель вызов инструментов.|
|`config.modelCatalog[].inline.providers.*.models.*.capabilities.temperature`|boolean|Принимает ли модель параметр temperature.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning`|object|Способы управления рассуждением.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning.toggle`|boolean|Можно ли включать и выключать рассуждение.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning.effort`|[]string|Допустимые уровни усилий.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning.budgetTokens`|object|Допустимый диапазон бюджета токенов рассуждения.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning.budgetTokens.min`|integer|Минимальный бюджет токенов рассуждения.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning.budgetTokens.max`|integer|Максимальный бюджет токенов рассуждения.|
|`config.database`|object|Основная база данных, используемая локальными функциями среды выполнения. Здесь также хранятся журналы запросов, если<br>в `config.logging.database` не задан собственный `url` или `enabled: false`.|
|`config.database.url`|string|URL подключения к базе данных. URL с префиксом postgres:// или postgresql:// использует Postgres; любое другое значение трактуется как база данных SQLite.|
|`config.database.maxConnections`|integer|Максимальное число соединений в пуле этой базы данных. По умолчанию 5.<br>Если настройки базы данных для журнала запросов и хранилища конфигурации совпадают, они используют общий пул<br>с этим ограничением.|
|`config.storage`|object|Определяет, записывается ли конфигурация из веб-интерфейса в файл конфигурации или в слой изменений в базе данных.|
|`config.storage.mode`|enum|Возможные значения: `file`, `hybrid`, `readOnly`.|
|`config.fileAccess`|object|Ограничивает файлы ресурсов, которые могут использоваться при проверке конфигурации через API и для TLS бэкендов xDS.<br>Применяется самый длинный совпадающий префикс. При равной длине приоритет имеет `deny`.|
|`config.fileAccess.allow`|[]string|Разрешённые префиксы абсолютных путей. Пустой список разрешает любой путь, который проходит правила запрета.|
|`config.fileAccess.deny`|[]string|Запрещённые префиксы абсолютных путей в дополнение к префиксам по умолчанию `/dev`, `/proc` и `/sys`.|
|`config.caAddress`|string|Адрес центра сертификации, выпускающего сертификаты SPIFFE.|
|`config.caAuthToken`|string|Токен аутентификации для взаимодействия с центром сертификации.|
|`config.xdsAddress`|string|Адрес плоскости управления xDS для динамической конфигурации.|
|`config.xdsAuthToken`|string|Токен аутентификации для взаимодействия с плоскостью управления xDS.|
|`config.spiffe`|object|Настройки локального SPIFFE Workload API.<br>Если заданы, слушатели и бэкенды могут получать удостоверение TLS из SPIFFE.|
|`config.spiffe.endpoint`|string|Конечная точка SPIFFE Workload API (например, `unix:///run/spire/agent.sock`).|
|`config.namespace`|string|Пространство имён Kubernetes для этого экземпляра шлюза.|
|`config.gateway`|string|Имя шлюза. Обязательно при настройке xDS.|
|`config.trustDomain`|string|Домен доверия SPIFFE для этого шлюза.|
|`config.additionalTrustDomains`|string|Список дополнительных доменов доверия SPIFFE через запятую, принимаемых во входящих соединениях HBONE.<br>Локальный trust_domain всегда включён неявно.|
|`config.skipValidateTrustDomain`|boolean|При true пропускается проверка домена доверия SPIFFE во входящих соединениях HBONE.|
|`config.serviceAccount`|string|Сервисная учётная запись Kubernetes для шлюза, используемая в его удостоверении SPIFFE.|
|`config.clusterId`|string|Идентификатор кластера, в котором работает шлюз. По умолчанию "Kubernetes".|
|`config.network`|string|Имя сети шлюза, используемое при маршрутизации с учётом расположения.|
|`config.adminAddr`|string|Адрес административного веб-интерфейса в формате "ip:port", "localhost:port", "unix:/path/to/socket" или "off"|
|`config.standardAttributes`|object|Стандартные атрибуты журнала запросов, заполняемые для локальных функций, использующих базу данных.|
|`config.standardAttributes.user`|string|Выражение CEL для заполнения атрибута `agentgateway.user` в журнале запросов.|
|`config.standardAttributes.group`|string|Выражение CEL для заполнения атрибута `agentgateway.group` в журнале запросов.|
|`config.standardAttributes.session`|string|Выражение CEL, определяющее сеанс запроса; доступно в CEL как `request.agent.session`.<br>Если не задано или завершается ошибкой, сеанс определяется по известным заголовкам агентов,<br>например `x-claude-code-session-id`. Верните `null`, чтобы указать отсутствие сеанса у запроса.|
|`config.statsAddr`|string|Адрес сервера статистики и метрик в формате "ip:port", "localhost:port", "unix:/path/to/socket" или "off"|
|`config.histograms`|enum|Представление гистограмм для сбора. Нативные гистограммы доступны только в формате<br>Prometheus protobuf. По умолчанию classic.<br>Возможные значения: `classic`, `native`, `both`.|
|`config.readinessAddr`|string|Адрес сервера проверки готовности в формате "ip:port", "localhost:port", "unix:/path/to/socket" или "off"|
|`config.session`|object|Настройки управления сеансами с сохранением состояния|
|`config.session.key`|string|Ключ защиты сеансов AES-256-GCM для токенов сеанса.<br>Если не задан, ключ генерируется при наличии доступа на запись к файлу конфигурации или базе данных.<br>Задайте `disabled`, чтобы не шифровать сеансы.<br>Например, ключ можно сгенерировать командой `openssl rand -hex 32`.|
|`config.mcp`|object|Настройки шлюза MCP.|
|`config.mcp.sessionTtl`|string|Время жизни сеансов MCP до автоматического закрытия. По умолчанию 30 минут.|
|`config.sensitiveHeaders`|[]string|Дополнительные заголовки запросов, значения которых нужно скрывать в выводе трассировки и отладки.|
|`config.customFunctions`|string|Пользовательские функции CEL, доступные во всех выражениях CEL. Позволяют определять повторно используемые фрагменты<br>для любых выражений.<br>Задаются блочной строкой с одним или несколькими определениями, например:<br>`customFunctions: |`<br>`  isInternal() { request.headers["x-env"] == "internal" }`<br>`  this.joined(prefix, parts...) { prefix + this + parts.join("") }`|
|`config.connectionTerminationDeadline`|string|Максимальное время ожидания корректного закрытия соединений при завершении работы.|
|`config.connectionMinTerminationDeadline`|string|Минимальное время для корректного закрытия соединений. По умолчанию ноль.|
|`config.workerThreads`|string|Число рабочих потоков асинхронной среды выполнения. Принимает число или строку, например "auto".|
|`config.tracing`|object|Настройки распределённой трассировки.|
|`config.tracing.otlpEndpoint`|string|URL конечной точки коллектора OTLP для экспорта трассировок.|
|`config.tracing.headers`|object|Заголовки HTTP для экспорта трассировок OTLP, например заголовки аутентификации.|
|`config.tracing.otlpProtocol`|enum|Транспортный протокол OTLP: `grpc` или `http`.<br>Возможные значения: `grpc`, `http`.|
|`config.tracing.fields`|object|Пользовательские поля для добавления в интервалы трассировки или удаления из них.|
|`config.tracing.fields.remove`|[]string|Имена полей для удаления из записей журнала.|
|`config.tracing.fields.add`|object|Сопоставление имени поля с выражением CEL, вычисляющим значение для добавления в журнал.|
|`config.tracing.randomSampling`|string|Выражение для определения доли *случайной выборки*.<br>Случайная выборка создаёт новый интервал трассировки, если входящий запрос ещё не имеет трассировки.<br>Результатом должно быть число с плавающей точкой от 0.0 до 1.0 (0–100%) или true/false.<br>По умолчанию 'false'.|
|`config.tracing.clientSampling`|string|Выражение для определения доли *клиентской выборки*.<br>Клиентская выборка определяет, создавать ли новый интервал трассировки, если у входящего запроса уже есть трассировка.<br>Результатом должно быть число с плавающей точкой от 0.0 до 1.0 (0–100%) или true/false.<br>По умолчанию 'true'.|
|`config.tracing.path`|string|Путь OTLP. По умолчанию /v1/traces|
|`config.logging`|object|Настройки журналирования: фильтр, уровень, формат и пользовательские поля.|
|`config.logging.filter`|string|Выражение CEL, выбирающее запросы для записи в журнал.|
|`config.logging.fields`|object|Пользовательские поля для добавления в записи журнала или удаления из них.|
|`config.logging.fields.remove`|[]string|Имена полей для удаления из записей журнала.|
|`config.logging.fields.add`|object|Сопоставление имени поля с выражением CEL, вычисляющим значение для добавления в журнал.|
|`config.logging.level`|string|Уровень журналирования: один уровень (например, `info`), строка уровней по модулям через запятую (например, `info,agent_core=trace`) или список уровней по модулям (например, `[info, agent_core=trace]`).|
|`config.logging.format`|enum|Формат журнала: `text` или `json`.<br>Возможные значения: `text`, `json`.|
|`config.logging.database`|object|База данных журналов запросов. Если параметр отсутствует или равен null, журналы запросов сохраняются в `config.database`,<br>если она задана. Установите `enabled: false`, чтобы отключить хранение журналов запросов.|
|`config.logging.database.enabled`|boolean|Сохранение журналов запросов в базе данных. Если параметр отсутствует, журналы сохраняются, когда задан хотя бы один из параметров `url` или<br>`config.database.url`; иначе они не сохраняются. При значении true один из них обязателен. При<br>значении false хранилище журналов запросов не запускается, даже если задана `config.database`.|
|`config.logging.database.url`|string|URL подключения к базе данных журналов запросов. URL с префиксом postgres:// или postgresql:// использует Postgres; любое другое значение трактуется как база данных SQLite.<br>По умолчанию используется `config.database`.|
|`config.logging.database.maxConnections`|integer|Максимальное число соединений, открываемых в пуле соединений этой базы данных. По умолчанию 5.<br>Можно задать только вместе с `url`. Без `url` используются пул `config.database` и его ограничение.<br>Если задан `url`, пул используется совместно только при совпадении обоих параметров `url` и `maxConnections`<br>с параметрами `config.database`.|
|`config.metrics`|object|Настройки метрик, включая исключение метрик и пользовательские поля.|
|`config.metrics.remove`|[]string|Имена метрик, исключаемых из сбора.|
|`config.metrics.fields`|object|Пользовательские поля, добавляемые ко всем метрикам. Значения не ограничены; каждое отдельное значение создаёт<br>новый временной ряд.|
|`config.metrics.fields.add`|object|Сопоставление имени поля с выражением CEL, вычисляющим значение для добавления к метрикам.|
|`config.backend`|object|Настройки соединений с бэкендами, включая keepalive, тайм-ауты и пулы.|
|`config.backend.keepalives`|object|Настройки TCP keepalive для соединений с бэкендами.|
|`config.backend.keepalives.enabled`|boolean|Включает проверки TCP keepalive для соединений с бэкендами. По умолчанию true.|
|`config.backend.keepalives.time`|string|Время простоя до отправки первой проверки keepalive.|
|`config.backend.keepalives.interval`|string|Интервал между последовательными проверками keepalive.|
|`config.backend.keepalives.retries`|integer|Число проверок без подтверждения, после которого соединение считается неработающим.|
|`config.backend.connectTimeout`|string|Максимальное время ожидания установления соединения с бэкендом. По умолчанию 11 секунд.|
|`config.backend.poolIdleTimeout`|string|Максимальное время сохранения незанятого соединения.|
|`config.backend.poolMaxSize`|integer|Максимальное число соединений в пуле для каждого имени хоста. Если задано, ограничивает<br>общее число сохраняемых соединений с каждым хостом.<br>Примечание: дополнительные соединения всё равно создаются, но не сохраняются в незанятом состоянии.<br>Если не задано, ограничения нет|
|`config.backend.h2KeepaliveInterval`|string|Интервал между кадрами HTTP/2 PING для проверки работоспособности соединений с бэкендами.<br>PING отправляется и по незанятым соединениям, чтобы заранее удалять неработающие соединения из пула.<br>По умолчанию отключено ("0s"). Примечание: многие серверы gRPC требуют минимального интервала PING<br>и отклоняют соединения с более частыми проверками.|
|`config.backend.h2KeepaliveTimeout`|string|Время ожидания PING ACK, после которого соединение считается неработающим и закрывается.<br>Применяется только при заданном h2_keepalive_interval. По умолчанию 5s.|
|`config.backend.allowDynamicLoopback`|boolean|Разрешает динамическим бэкендам подключаться к адресам обратной петли и link-local (например, серверам<br>облачных метаданных). По умолчанию отключено, поскольку даёт запросам доступ к локальным сервисам<br>шлюза.|
|`config.callouts`|object|Настройки вызовов от имени самого шлюза: получения учётных данных облачных провайдеров,<br>загрузки JWKS, обнаружения OIDC и внешней авторизации.|
|`config.callouts.tunnel`|object|HTTP-прокси для туннелирования исходящих вызовов. Если не задан, используются переменные окружения `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`<br>и `NO_PROXY`.<br>Вызовы к бэкендам с собственной политикой туннелирования, сервисам Kubernetes и адресам обратной петли или<br>link-local (например, серверам облачных метаданных) отправляются напрямую.|
|`config.callouts.tunnel.url`|string|URL прокси, например `http://proxy.example.com:3128`.|
|`config.callouts.tunnel.noProxy`|[]string|Назначения, доступные без прокси, в синтаксисе `NO_PROXY`: имена хостов (с совпадением поддоменов),<br>IP-адреса, CIDR или `*`.|
|`config.hbone`|object|Настройки протокола HBONE (туннель HTTP/2 CONNECT).|
|`config.hbone.windowSize`|integer|Размер окна управления потоком HTTP/2 для отдельного потока, в байтах. По умолчанию 4 МиБ.|
|`config.hbone.connectionWindowSize`|integer|Размер окна управления потоком HTTP/2 на уровне соединения, в байтах. По умолчанию 16 МиБ.|
|`config.hbone.frameSize`|integer|Максимальный размер кадра HTTP/2 в байтах. По умолчанию 1 МиБ.|
|`config.hbone.poolMaxStreamsPerConn`|integer|Максимальное число одновременных потоков на соединение в пуле. По умолчанию 100.|
|`config.hbone.poolUnusedReleaseTimeout`|string|Время, после которого неиспользуемые соединения в пуле освобождаются.|

