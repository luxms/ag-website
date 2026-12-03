---
title: Сетевая авторизация
weight: 20
description: "Управляйте доступом на уровне L4 с помощью выражений CEL."
aliases:
  - ../network-authz/
---

Применяется к: {{< badge content="Входящее соединение" path="/documentation/configuration/overview/">}}

Сетевая авторизация управляет доступом на транспортном уровне L4 до обработки HTTP. Вы можете применять политики к трафику без HTTP, например обычным TCP- и TLS-соединениям, и сочетать контроль L4 и L7 с [авторизацией HTTP]({{< link-hextra path="/documentation/configuration/security/authorization/http-authz/" >}}).

Сетевая авторизация использует [выражения CEL]({{< link-hextra path="/reference/cel/" >}}), вычисляемые в контексте источника и назначения соединения.

## Конфигурация {#configuration}

Настройте сетевую авторизацию как политику входящих соединений в `frontendPolicies.networkAuthorization`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
frontendPolicies:
  networkAuthorization:
    rules:
    - allow: 'source.address == "10.0.0.0" || source.address == "10.0.0.1"'
    - deny: 'source.address == "192.168.1.100"'
    - require: 'source.port > 1024'

gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8080
```

## Правила {#rules}

Сетевая авторизация поддерживает те же типы правил, что и авторизация HTTP:

| Тип правила | Поведение |
|-----------|----------|
| `allow` | Соединение разрешается при совпадении любого правила `allow`. |
| `deny` | Соединение отклоняется при совпадении любого правила `deny`. |
| `require` | Для продолжения соединения должны совпасть все правила `require`. |

Порядок проверки:
1. Если правил нет, соединение разрешается.
2. Соединение отклоняется при совпадении любого правила `deny`.
3. Должны совпасть все правила `require`.
4. Если совпало любое правило `allow`, соединение разрешается.
5. Если есть только правила `deny`, не совпавшие с ними соединения разрешаются (список запретов).
6. Если есть правила `allow`, но ни одно не совпало, соединение отклоняется (список разрешений).

Некоторые переменные CEL не заданы для части соединений. Правило, ссылающееся на незаданную переменную, никогда не совпадает. Тогда `require` отклоняет соединение, а `deny` пропускает его. Условия заполнения переменных см. в разделе [Контекст CEL](#cel-context).

## Контекст CEL {#cel-context}

В правилах сетевой авторизации доступны следующие переменные CEL. Полный список переменных agentgateway см. в [справочнике CEL]({{< link-hextra path="/reference/cel/" >}}).

| Переменная | Тип | Описание |
|----------|------|-------------|
| `source.address` | `string` | IP-адрес клиентского соединения. |
| `source.port` | `int` | Порт клиентского соединения. |
| `source.spiffeId` | `string` | SPIFFE ID клиентского сертификата: первое альтернативное имя субъекта (SAN) с URI `spiffe://`. Задаётся только при проверке клиентских сертификатов шлюзом. |
| `source.identity` | `object` | Удостоверение клиентского сертификата в формате Istio с полями `trustDomain`, `namespace` и `serviceAccount`. Задаётся только для SPIFFE ID в формате `spiffe://<trust-domain>/ns/<namespace>/sa/<service-account>`. Со строкой сравнивайте отдельные поля, а не весь объект. |
| `source.subjectAltNames` | `list(string)` | Альтернативные имена субъекта клиентского сертификата. |
| `source.subject`, `source.subjectCn`, `source.issuer` | `string` | Субъект, общее имя субъекта (CN) и издатель клиентского сертификата. |
| `destination.address` | `string` | IP-адрес agentgateway, к которому подключился клиент. Это локальный адрес слушателя, а не адрес бэкенда, которому передаётся соединение. |
| `destination.port` | `int` | Порт agentgateway, к которому подключился клиент. |
| `destination.hostname` | `string` | Имя хоста Server Name Indication (SNI), прочитанное agentgateway при установлении TLS-соединения. Задаётся только на слушателях с протоколом `TLS`. Не задано на слушателях HTTP и HTTPS, даже если клиент отправляет SNI, а также при отсутствии SNI. См. предупреждение ниже. |

> [!WARNING]
> `destination.hostname` задаётся только на слушателях с протоколом `TLS`. На слушателях HTTP и HTTPS оно не задано даже при отправке SNI клиентом, а также не задано для клиентов без SNI. Правило `require` с незаданной переменной никогда не совпадает и запрещает все такие соединения. Проверьте его на ожидаемом трафике перед использованием.

## Примеры {#examples}

### Разрешение только частных сетей {#allow-only-private-network-ranges}

```yaml
frontendPolicies:
  networkAuthorization:
    rules:
    - allow: 'cidr("10.0.0.0/8").containsIP(source.address) || cidr("172.16.0.0/12").containsIP(source.address) || cidr("192.168.0.0/16").containsIP(source.address)'
```

### Обязательное удостоверение клиента mTLS {#require-mtls-client-identity}

Разрешайте доступ только клиентам с определённым SPIFFE ID в сертификате. Шлюз должен проверять клиентские сертификаты: укажите в `root` его настроек `tls` выдавший их центр сертификации. Без `root` переменные клиентского сертификата не заданы, и правило отклоняет все соединения.

```yaml
frontendPolicies:
  networkAuthorization:
    rules:
    - require: 'source.spiffeId == "spiffe://cluster.local/ns/default/sa/my-service"'

gateways:
  default:
    port: 3443
    tls:
      cert: certs/cert.pem
      key: certs/key.pem
      root: certs/ca.pem
routes:
- backends:
  - host: localhost:8080
```

Того же клиента можно определить и другими способами:

* `'"spiffe://cluster.local/ns/default/sa/my-service" in source.subjectAltNames'` проверяет все SAN клиентского сертификата.
* `'source.identity.namespace == "default" && source.identity.serviceAccount == "my-service"'` проверяет части SPIFFE ID в формате Istio.

Не сравнивайте `source.identity` со строкой SPIFFE ID. `source.identity` — объект, поэтому сравнение никогда не совпадает, и правило отклоняет всех клиентов.

### Обязательный TLS SNI {#require-tls-sni}

Для TLS-соединений используйте `destination.hostname`, чтобы требовать определённое имя хоста SNI до продолжения соединения. Поскольку это правило `require`, соединение без SNI ему не соответствует и отклоняется. Применяйте политику только к слушателям с протоколом `TLS`.

```yaml
frontendPolicies:
  networkAuthorization:
    rules:
    - require: 'destination.hostname == "db.internal.example.com"'
```

### Многоуровневый контроль L4+L7 {#layered-l4l7-controls}

Сочетайте сетевую авторизацию с авторизацией HTTP для многоуровневой защиты.

```yaml
frontendPolicies:
  networkAuthorization:
    rules:
    - allow: 'cidr("10.0.0.0/8").containsIP(source.address)'

gateways:
  default:
    port: 3000
routes:
- backends:
  - host: localhost:8080
  policies:
    authorization:
      rules:
      - require: 'jwt.aud == "my-service"'
```

В этом примере на сетевом уровне принимаются только соединения из диапазона `10.0.0.0/8`. Они также должны предоставить действительный JWT с нужным утверждением аудитории.
