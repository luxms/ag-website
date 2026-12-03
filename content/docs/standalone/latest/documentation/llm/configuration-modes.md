---
title: Конфигурация LLM на основе маршрутов
weight: 100
description: "Используйте обычную конфигурацию HTTP-маршрутизации для сложных сценариев: маршрутизации по пути и бэкендов без LLM."
---

Agentgateway предлагает два способа настройки провайдеров LLM для разных сценариев.

- [Конфигурация на основе LLM](#simplified-llm-configuration)
- [Конфигурация на основе маршрутов](#routing-based-configuration)

Оба режима обслуживают трафик на [шлюзе]({{< link-hextra path="/documentation/configuration/gateways/" >}}), определяющем порт прослушивания agentgateway. Различается способ описания обслуживаемого трафика: раздел `llm` описывает модели, а `routes` — маршруты HTTP и бэкенды.

## Выбор режима {#choosing-between-the-two}

Выберите подходящий режим конфигурации с помощью следующей схемы решений.

> [!NOTE]
> При необходимости оба режима можно использовать в одном файле, но для большинства сценариев достаточно одного.

| Вопрос | Ответ | Рекомендация |
|----------|--------|----------------|
| Вы направляете запросы только провайдерам LLM? | Да | Конфигурация на основе LLM |
| Нужна маршрутизация по моделям с сопоставлением заголовков? | Да | Конфигурация на основе LLM |
| Нужна собственная маршрутизация по пути, например `/openai`, `/anthropic`? | Да | Конфигурация на основе маршрутов |
| Нужна маршрутизация к бэкендам без LLM? | Да | Конфигурация на основе маршрутов |
| Нужно обслуживать разный контент на разных портах? | Да | Конфигурация на основе маршрутов |

## Упрощённая конфигурация LLM {#simplified-llm-configuration}

Упрощённая конфигурация `llm` предназначена специально для сценариев LLM. Используйте её, если основная задача — маршрутизация трафика провайдерам LLM.

В документации обычно используется упрощённая конфигурация LLM.

### Описание {#about}

Когда использовать упрощённую конфигурацию LLM:

- Вы создаёте шлюз LLM или прокси ИИ.
- Нужно направлять запросы одному или нескольким провайдерам LLM.
- Нужна маршрутизация по моделям с сопоставлением заголовков.
- Нужны политики для LLM, например аутентификация JWT или авторизация.

Преимущества этого подхода:

- **Краткость**: меньше настроек для типичных сценариев LLM.
- **Ориентация на модели**: основное внимание моделям LLM, а не маршрутизации HTTP.
- **Политики LLM**: встроенная поддержка аутентификации JWT и правил авторизации.
- **Несколько провайдеров**: простой синтаксис маршрутизации к нескольким провайдерам.

### Пример {#example}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
```

### Расширенный пример с политиками и сопоставлением {#advanced-example-with-policies-and-matching}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

llm:
  policies:
    jwtAuth:
      issuer: agentgateway.dev
      audiences: [api.example.com]
      jwks:
        file: ./public-key.json
    authorization:
      rules:
      - 'jwt.email.endsWith("@example.com")'
  models:
  - name: claude-haiku
    provider: anthropic
    params:
      model: claude-3-5-haiku-20241022
      apiKey: "$ANTHROPIC_API_KEY"
    matches:
    - headers:
      - name: x-org
        value:
          exact: engineering
  - name: gpt-4
    provider: openAI
    params:
      model: gpt-4o
      apiKey: "$OPENAI_API_KEY"
```

### Порты слушателя LLM и TLS {#llm-listener-ports-and-tls}

Чтобы задать порт и TLS для трафика LLM, определите шлюз и привяжите к нему раздел `llm`. Если поле `gateways` не задано, раздел `llm` привязывается к шлюзу `default`. Разделы `mcp` и `ui` привязываются так же, поэтому все три могут использовать один порт.

Если в файле вообще нет шлюзов, как в базовом примере выше, неявный шлюз `default` обслуживает LLM на порту `4000`, а MCP — на порту `3000`. Запросы используют совместимые с OpenAI пути, например `http://localhost:4000/v1/chat/completions`.

> [!NOTE]
> Поля `llm.port`, `llm.tls` и `mcp.port` устарели в пользу шлюзов. Они продолжают работать и при задании переопределяют эти значения по умолчанию.

Используйте поле шлюза `tls` для обслуживания трафика LLM по TLS.
- В большинстве развёртываний нужны только `cert` и `key`.
- Используйте `root` для собственного набора доверенных сертификатов или mTLS.
- Другие расширенные настройки TLS: `cipherSuites`, `minTLSVersion`, `maxTLSVersion` и `keyExchangeGroups`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
gateways:
  default:
    port: 8443
    tls:
      cert: /etc/agentgateway/tls/tls.crt
      key: /etc/agentgateway/tls/tls.key
llm:
  models:
  - name: "*"
    provider: openAI
    params:
      apiKey: "$OPENAI_API_KEY"
mcp:
  targets:
  - name: tools
    stdio:
      cmd: npx
      args: ["@modelcontextprotocol/server-everything"]
```

Подробнее о слушателе MCP см. [Обзор MCP]({{< link-hextra path="/documentation/mcp/" >}}).

## Конфигурация на основе маршрутов {#routing-based-configuration}

Конфигурация `gateways` и `routes` предоставляет полный контроль маршрутизации HTTP. Используйте её для расширенной HTTP-маршрутизации или бэкендов без LLM.

### Описание {#about-1}

Когда использовать конфигурацию на основе маршрутов:

- Нужна сложная HTTP-маршрутизация по путям, методам или параметрам запроса.
- Вы направляете запросы и провайдерам LLM, и бэкендам без LLM.
- Нужен детальный контроль слушателей и портов.
- Нужны расширенные политики HTTP, например CORS, ограничение частоты запросов или преобразования.

Преимущества этого подхода:
- **Гибкая маршрутизация**: все возможности HTTP-маршрутизации с сопоставлением путей, методов, параметров и заголовков.
- **Разные бэкенды**: маршрутизация к LLM и бэкендам без LLM в одной конфигурации.
- **Политики HTTP**: доступ ко всем политикам уровня HTTP, включая CORS, ограничение частоты и преобразования.
- **Несколько шлюзов**: разные порты и протоколы с обслуживанием одного маршрута несколькими шлюзами.

### Пример {#example-1}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

gateways:
  default:
    port: 3000
    protocol: HTTP
routes:
- backends:
  - ai:
      name: openai
      provider:
        openAI:
          model: {{< reuse "agw-docs/snippets/openai-model.md" >}}
  policies:
    backendAuth:
      key: "$OPENAI_API_KEY"
```

### Расширенный пример HTTP-маршрутизации {#advanced-example-with-http-routing}

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}

gateways:
  default:
    port: 3000
    protocol: HTTP
routes:
# Route OpenAI requests
- name: openai-route
  matches:
  - path:
      pathPrefix: /openai
  backends:
  - ai:
      name: openai
      provider:
        openAI:
          model: gpt-4o
  policies:
    backendAuth:
      key: "$OPENAI_API_KEY"
# Route Anthropic requests
- name: anthropic-route
  matches:
  - path:
      pathPrefix: /anthropic
  backends:
  - ai:
      name: anthropic
      provider:
        anthropic:
          model: claude-3-5-haiku-20241022
  policies:
    backendAuth:
      key: "$ANTHROPIC_API_KEY"
# Non-LLM backend
- name: api-route
  matches:
  - path:
      pathPrefix: /api
  backends:
  - host: api.example.com:443
```
