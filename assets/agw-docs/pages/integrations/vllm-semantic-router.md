[vLLM Semantic Router (vSR)](https://vllm-sr.ai/) классифицирует запросы LLM и выбирает модель по содержимому промпта. С agentgateway это семантическое решение принимается до маршрутизации, сохраняя применение политик шлюза и запись телеметрии моделей, токенов, задержек и стоимости. Поддерживаемые типы клиентских и серверных API см. в [справочнике vSR Router API](https://vllm-sr.ai/docs/api/router/).

Интеграция использует vLLM Semantic Router (vSR) для выбора модели, а не vLLM для выполнения инференса. vSR выбирает модель, agentgateway направляет запрос соответствующему бэкенду, а тот выполняет модель и возвращает ответ.

{{< conditional-text include-if="kubernetes" >}}
Об инференсе vLLM см. [vLLM как провайдер инференса]({{< link-hextra path="/integrations/llm/providers/vllm/" >}}).
{{< /conditional-text >}}
{{< conditional-text include-if="standalone" >}}
О подключении к совместимому с OpenAI API vLLM см. [Собственные провайдеры]({{< link-hextra path="/integrations/llm/providers/custom/" >}}).
{{< /conditional-text >}}

## Как работает интеграция {#how-the-integration-works}

{{< reuse-image-light src="img/integrations/vllm-semantic-router-flow.svg" alt="Клиент отправляет запрос agentgateway. Agentgateway обменивается запросом и решением о модели с vLLM Semantic Router через ExtProc, проверяет доступ к модели, пересылает запрос выбранному бэкенду и записывает телеметрию." >}}
{{< reuse-image-dark srcDark="img/integrations/vllm-semantic-router-flow.svg" alt="Клиент отправляет запрос agentgateway. Agentgateway обменивается запросом и решением о модели с vLLM Semantic Router через ExtProc, проверяет доступ к модели, пересылает запрос выбранному бэкенду и записывает телеметрию." >}}

1. **Обработка запроса:** клиент отправляет запрос LLM в agentgateway, который вызывает vSR как {{< conditional-text include-if="kubernetes" >}}[внешний обработчик (ExtProc)]({{< link-hextra path="/documentation/traffic-management/extproc/" >}}){{< /conditional-text >}}{{< conditional-text include-if="standalone" >}}[внешний обработчик (ExtProc)]({{< link-hextra path="/documentation/configuration/traffic-management/extproc/" >}}){{< /conditional-text >}} {{< conditional-text include-if="kubernetes" >}}на этапе `PreRouting`, {{< /conditional-text >}}перед выбором модели.
2. **Выбор модели:** vSR оценивает настроенные [сигналы](https://vllm-sr.ai/docs/tutorials/signal/overview), например контент промпта или уровень клиента, и возвращает результат обработки, меняющий поле `model` запроса.
3. **Пересылка запроса:** agentgateway выбирает настроенный бэкенд по модели, применяет политики шлюза, например авторизацию модели, и отправляет запрос на инференс. Для наблюдаемости записываются использование и задержка.

При включённом [кэшировании ответов](https://vllm-sr.ai/docs/tutorials/plugin/response-cache/) vSR может вернуть сохранённую генерацию через ExtProc, позволяя agentgateway ответить без вызова бэкенда.

## Выбор способа интеграции {#choose-an-integration-path}

Настройте интеграцию по следующим руководствам и примерам.

{{< conditional-text include-if="kubernetes" >}}
{{< cards >}}
{{< card link="https://vllm-sr.ai/docs/installation/k8s/agentgateway/" title="Развёртывание vSR с agentgateway" description="Разверните компоненты в Kubernetes и настройте маршрутизацию к совместимым с vLLM задачам инференса по руководству vSR.">}}
{{< card link="https://github.com/agentgateway/agentgateway/tree/main/examples/llm-semantic-routing/k8s/cost-based" title="Оценка маршрутизации по стоимости" description="Выбирайте уровни облачных моделей и оценивайте результат с каталогом цен и OpenTelemetry.">}}
{{< card link="https://github.com/agentgateway/agentgateway/tree/main/examples/llm-semantic-routing/k8s/tier-aware" title="Маршрутизация по уровням с CRD" description="Используйте ресурсы IntelligentPool и IntelligentRoute с отдельной средой выполнения vSR для каждого уровня.">}}
{{< card link="https://github.com/agentgateway/agentgateway/tree/main/examples/llm-semantic-routing/response-cache/kubernetes" title="Кэширование ответов в Kubernetes" description="Настройте существующую установку agentgateway с vSR, Redis и опубликованным бэкендом поддержки HomeHub.">}}
{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x" >}}
{{< card link="https://github.com/agentgateway/agentgateway/tree/main/examples/llm-semantic-routing/k8s/tier-aware-single-runtime" title="Маршрутизация по уровням в одной среде" description="Объедините сигналы уровня и ключевых слов в одной среде vSR с канонической YAML-конфигурацией из ConfigMap." >}}
{{< /version >}}
{{< /cards >}}

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x" >}}
Пример с одной средой использует ресурсы `AgentgatewayModel` и требует agentgateway v1.5.0 или выше, соответствующие CRD и экспериментальную настройку API моделей из README.
{{< /version >}}
{{< /conditional-text >}}
{{< conditional-text include-if="standalone" >}}
{{< cards >}}
{{< card link="https://github.com/agentgateway/agentgateway/tree/main/examples/llm-semantic-routing/standalone/tier-aware-single-runtime" title="Автономная маршрутизация по уровням" description="Запустите agentgateway и одну среду vSR с YAML-конфигурацией через Docker Compose и проверьте выбор моделей и контроль доступа." >}}
{{< card link="https://github.com/agentgateway/agentgateway/tree/main/examples/llm-semantic-routing/response-cache/standalone" title="Автономное кэширование ответов" description="Настройте существующий автономный шлюз с vSR, Redis и опубликованным бэкендом поддержки HomeHub из Docker Compose." >}}
{{< /cards >}}

Настройте учётные данные, запустите контейнеры, отправьте запросы и удалите ресурсы по README примера.
{{< /conditional-text >}}

Для запроса дополнительного примера [создайте задачу в репозитории agentgateway](https://github.com/agentgateway/agentgateway/issues) и опишите сценарий.

## Особенности интеграции {#integration-considerations}

- **Выбор модели клиентом:** примеры используют `model: "auto"` для семантического выбора. Это условность политики примера, а не зарезервированная модель agentgateway. Если клиенты могут явно выбирать модели, проверяйте права доступа в agentgateway и решениях vSR. {{< conditional-text include-if="kubernetes" >}}Можно [проверять тело запроса]({{< link-hextra path="/documentation/traffic-management/transformations/validate/" >}}), требуя автоматический выбор.{{< /conditional-text >}}
- **Выбор бэкенда:** vSR выбирает модели облачных провайдеров или задач инференса в собственной инфраструктуре. Настройте соответствующего [провайдера LLM]({{< link-hextra path="/integrations/llm/providers/" >}}) или бэкенд маршрута в agentgateway.
- **Имена моделей:** согласуйте имена от vSR с моделями в маршрутах agentgateway, конфигурации провайдеров и каталоге цен. {{< conditional-text include-if="kubernetes" >}}Стабильные клиентские имена можно предоставить через [псевдонимы моделей]({{< link-hextra path="/documentation/llm/alias/" >}}).{{< /conditional-text >}}
{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x" >}}
- **Доверенный контекст уровня:** примеры с одной средой используют клиентские заголовки идентификатора и уровня для демонстрации маршрутизации, а не аутентификации. До открытия доступа проверяйте идентичность и связывайте заголовки с доверенными правами перед запуском ExtProc. Аутентификация ключом API сама по себе не проверяет клиентский уровень.
{{< /version >}}
- **Стоимость и наблюдаемость:** vSR принимает семантическое решение. Agentgateway остаётся источником телеметрии завершённых запросов и рассчитывает фактическую стоимость при настроенном [каталоге цен моделей]({{< link-hextra path="/documentation/llm/cost-controls/costs/" >}}). Используйте [метрики и журналы LLM]({{< link-hextra path="/documentation/llm/observability/" >}}) {{< conditional-text include-if="kubernetes" >}}или [стек OpenTelemetry]({{< link-hextra path="/documentation/observability/otel-stack/" >}}) {{< /conditional-text >}}для оценки результата.

Перед широким внедрением сравните маршрутизируемый трафик с базовым вариантом на фиксированной более мощной модели. Проверьте выбор нужных уровней, затем оцените выполнение задач, отзывы пользователей, повторы и частоту эскалаций вместе со стоимостью и задержкой.

## Примеры кэша ответов {#response-cache-examples}

[Обзор кэша ответов](https://github.com/agentgateway/agentgateway/tree/main/examples/llm-semantic-routing/response-cache) описывает попадания и промахи кэша и общую проверку из четырёх запросов для обоих развёртываний. Примеры проверены с agentgateway v1.6.0 и закрепляют vSR v0.4.0. Версии и режимы обработки ExtProc см. в README соответствующего варианта.

Оба примера используют опубликованный [демонстрационный сервис поддержки HomeHub](https://github.com/solo-io/homehub-support-demo), возвращающий фиксированные ответы без вызова провайдера LLM. Учётные данные LLM и локальная сборка образа бэкенда не нужны. При промахе agentgateway вызывает HomeHub и передаёт ответ через vSR для сохранения в Redis. При попадании vSR возвращает кэшированную генерацию через ExtProc без вызова HomeHub.

Примеры отправляют запросы Chat Completions с `stream: false`. Эта клиентская настройка независима от обработки тела ExtProc: запросы используют `FullDuplexStreamed`, а ответы — `Buffered`, чтобы vSR кэшировал полный JSON. Для связи поиска в кэше с сохранением ответа используйте уникальный `X-Request-ID` каждого запроса. Проверяйте попадания по заголовку ответа `x-vsr-cache-hit` и неизменному счётчику запросов бэкенда HomeHub.

## Кэширование ответов в промышленной среде {#response-caching-in-production}

Примеры кэша используют фиксированные публичные ответы и один экземпляр Redis без аутентификации или TLS. При адаптации определите правила сопоставления ответов, круг пользователей кэша и управление данными Redis.

> [!NOTE]
> В vSR v0.4.0 каждый запрос должен содержать уникальный `X-Request-ID`, чтобы связать запрос с ответом и сохранить его в кэше. Генерируйте идентификатор в клиенте перед отправкой. Например, добавьте `-H "X-Request-ID: $(uuidgen)"` к команде curl.
>
> Добавлять заголовок преобразованием `llm.policies` для этой интеграции поздно: ExtProc выполняется раньше.

### Корректность кэша {#cache-correctness}

Проверьте порог сходства на типичных вопросах, включая похожие вопросы с разными ответами. Например, вопросы о HomeHub X2 и X3 могут совпасть, хотя инструкции сброса отличаются. Примеры используют `0.70` для демонстрации перефразирования; выбирайте порог по своим данным.

Используйте `scope: global` только для ответов, доступных всем. Для персональных ответов выбирайте подходящую область кэша и получайте идентичность из доверенных данных аутентификации. Задайте срок хранения с учётом частоты изменений и предусмотрите удаление устаревших записей. Режимы, области и сроки см. в [документации кэша vSR](https://vllm-sr.ai/docs/tutorials/plugin/response-cache/).

### Защита доступа {#protect-access}

Ограничьте сетевой доступ к vSR и Redis, включите аутентификацию Redis и TLS между agentgateway и vSR, а также между vSR и Redis. Храните учётные данные в хранилище секретов, например Kubernetes Secrets. См. [Безопасность Redis](https://redis.io/docs/latest/operate/oss_and_stack/management/security/).{{< conditional-text include-if="kubernetes" >}} О соединении agentgateway с vSR см. [TLS бэкенда agentgateway]({{< link-hextra path="/documentation/security/backendtls/" >}}).{{< /conditional-text >}}

### Эксплуатация Redis {#redis-operations}

Рассчитайте память и хранилище Redis с учётом ответов, векторов, срока хранения и объёма записи. Определите допустимые потери кэша и простой приложения, затем настройте сохранение, репликацию, переключение при отказе и резервное копирование. PVC Kubernetes и том автономного Compose сохраняют данные при перезапусках, но не обеспечивают высокую доступность. См. [Сохранение данных Redis](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/).
