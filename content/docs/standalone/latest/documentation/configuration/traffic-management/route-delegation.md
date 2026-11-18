---
title: Делегирование маршрутов
weight: 15
description: "Передавайте решения о маршрутизации группам маршрутов для независимого управления командами."
---

Передавайте решения о маршрутизации от родительского маршрута дочерним маршрутам группы. Делегирование позволяет разделить большую конфигурацию маршрутизации на меньшие независимо управляемые части.

## Обзор {#about}

С ростом числа маршрутов управлять всеми правилами в одной конфигурации становится сложнее. Делегирование разделяет конфигурацию, позволяя командам независимо управлять своими маршрутами.

В автономном режиме делегирование использует **группы маршрутов**. Родительский маршрут ссылается на группу как на бэкенд. Группа содержит дочерние маршруты для более конкретных путей внутри префикса родителя.

| Элемент | Описание |
|---|---|
| **Родительский маршрут** | Маршрут слушателя. Вместо прямой передачи бэкенду он ссылается на `routeGroup` в списке `backends`. Родитель должен использовать условие `pathPrefix`. |
| **Группа маршрутов** | Задаётся на верхнем уровне в `routeGroups`. Содержит `name` и список дочерних `routes`. |
| **Дочерний маршрут** | Маршрут внутри группы. Использует обычную логику сопоставления: путь, заголовки и параметры запроса. Для доступности путь должен попадать под префикс родителя. |

### Пример обработки запроса {#example-request-flow}

```
Request: /anything/team1/foo
         |
         v
   Parent Route (matches /anything/team1)
         |
         | delegates to routeGroup: team1-routes
         v
   Route Group "team1-routes"
         |
         | selects best matching child route
         v
   Child Route "child-foo" (matches /anything/team1/foo)
         |
         v
   Backend: team1-foo.example.com:8080
```

### Дополнительные сведения {#more-details}

Ознакомьтесь с особенностями делегирования маршрутов в автономном режиме.

| Аспект | Описание |
|---|---|
| Условие пути родителя | Родительский маршрут, делегирующий группе, должен использовать условие `pathPrefix`. |
| Область пути дочернего маршрута | Пути дочерних маршрутов должны попадать под префикс родителя. Например, для родителя `/api` путь дочернего маршрута должен начинаться с `/api`. |
| Циклическое делегирование | Agentgateway не допускает циклического делегирования. Если группа A делегирует группе B, а B — обратно A, agentgateway обнаруживает цикл во время выполнения и возвращает `500`. См. [Ответы об ошибках](#error-responses). |
| Отсутствующая группа маршрутов | Если маршрут ссылается на несуществующую `routeGroup`, agentgateway возвращает `404`, как для пути без совпадений. См. [Ответы об ошибках](#error-responses). |

## Перед началом {#before-you-begin}

{{< reuse "agw-docs/snippets/prereq-agentgateway.md" >}}

## Простое делегирование {#basic-delegation}

Делегируйте трафик родительского маршрута группе с двумя дочерними маршрутами.

В этом примере родительский маршрут сопоставляет префикс `/anything/team1` и делегирует группе `team1-routes`. В ней два дочерних маршрута: `child-foo` для `/anything/team1/foo` и `child-bar` для `/anything/team1/bar`.

1. Создайте файл конфигурации.

   ```sh
   cat > config.yaml <<'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
       protocol: HTTP
   routes:
   - name: parent-team1
     matches:
     - path:
         pathPrefix: /anything/team1
     backends:
     - routeGroup: team1-routes

   routeGroups:
   - name: team1-routes
     routes:
     - name: child-foo
       matches:
       - path:
           pathPrefix: /anything/team1/foo
       backends:
       - host: team1-foo.example.com:8080
     - name: child-bar
       matches:
       - path:
           pathPrefix: /anything/team1/bar
       backends:
       - host: team1-bar.example.com:8080
   EOF
   ```

2. Запустите шлюз.

   ```sh
   agentgateway -f config.yaml
   ```

3. Проверьте маршруты.

   ```sh
   # Matches parent -> delegates to team1-routes -> matches child-foo
   curl -i 127.0.0.1:3000/anything/team1/foo

   # Matches parent -> delegates to team1-routes -> matches child-bar
   curl -i 127.0.0.1:3000/anything/team1/bar

   # Matches parent prefix, but no child route matches -> 404
   curl -i 127.0.0.1:3000/anything/team1/other

   # Does not match parent prefix -> 404
   curl -i 127.0.0.1:3000/other
   ```

## Сопоставление заголовков и параметров запроса {#header-and-query-matching}

Родительские маршруты могут содержать условия заголовков и параметров запроса, определяющие делегируемые запросы. Дочерние маршруты независимо задают собственные условия. Для обращения к бэкенду запрос должен удовлетворять условиям и родителя, и дочернего маршрута.

В этом примере родитель сопоставляет `/anything/team1` только при наличии заголовка `x-team` и параметра запроса `env`. Группа содержит два дочерних маршрута:

* `child-foo` добавляет условие заголовка `x-role` к требованиям родителя. Для доступа к бэкенду запрос должен удовлетворять обоим наборам условий.
* `child-bar` сопоставляет только путь, без дополнительных условий заголовков и параметров. Любой делегированный родителем запрос маршрутизируется при совпадении пути.

1. Создайте файл конфигурации.

   ```sh
   cat > config.yaml <<'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
       protocol: HTTP
   routes:
   - name: parent-team1
     matches:
     - path:
         pathPrefix: /anything/team1
       headers:
       - name: x-team
         value:
           exact: team1
       query:
       - name: env
         value:
           exact: prod
     backends:
     - routeGroup: team1-routes

   routeGroups:
   - name: team1-routes
     routes:
     - name: child-foo
       matches:
       - path:
           pathPrefix: /anything/team1/foo
         headers:
         - name: x-role
           value:
             exact: admin
       backends:
       - host: team1-foo.example.com:8080
     - name: child-bar
       matches:
       - path:
           pathPrefix: /anything/team1/bar
       backends:
       - host: team1-bar.example.com:8080
   EOF
   ```

2. Запустите шлюз.

   ```sh
   agentgateway -f config.yaml
   ```

3. Проверьте маршруты.

   ```sh
   # child-foo: parent matchers + child's x-role header -> routed to child-foo
   curl -i "127.0.0.1:3000/anything/team1/foo?env=prod" \
     -H "x-team: team1" -H "x-role: admin"

   # child-foo: parent matchers only, missing child's x-role -> 404
   curl -i "127.0.0.1:3000/anything/team1/foo?env=prod" \
     -H "x-team: team1"

   # child-bar: parent matchers, child matches on path only -> routed to child-bar
   curl -i "127.0.0.1:3000/anything/team1/bar?env=prod" \
     -H "x-team: team1"

   # child-bar: missing parent matchers, not delegated -> 404
   curl -i 127.0.0.1:3000/anything/team1/bar
   ```

   Хосты бэкендов в этих примерах — заглушки, поэтому запрос, переданный дочернему маршруту, возвращает `503` вместо ответа бэкенда. Ответ `404` означает, что запрос не был делегирован.

## Многоуровневое делегирование {#multi-level-delegation}

Дочерние маршруты группы могут делегировать другим группам, образуя многоуровневую иерархию. Agentgateway обнаруживает циклы при выполнении и возвращает ошибку, если цепочка возвращается к уже посещённой группе.

В этом примере родитель делегирует `/api` группе маршрутов. Один дочерний маршрут напрямую обрабатывает `/api/users`, а другой делегирует `/api/orders` второй группе с более конкретными маршрутами.

1. Создайте файл конфигурации.

   ```sh
   cat > config.yaml <<'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
       protocol: HTTP
   routes:
   - name: parent-api
     matches:
     - path:
         pathPrefix: /api
     backends:
     - routeGroup: api-routes

   routeGroups:
   - name: api-routes
     routes:
     - name: child-users
       matches:
       - path:
           pathPrefix: /api/users
       backends:
       - host: users-service.example.com:8080
     - name: child-orders
       matches:
       - path:
           pathPrefix: /api/orders
       backends:
       - routeGroup: orders-routes
   - name: orders-routes
     routes:
     - name: grandchild-list
       matches:
       - path:
           pathPrefix: /api/orders/list
       backends:
       - host: orders-list.example.com:8080
     - name: grandchild-detail
       matches:
       - path:
           pathPrefix: /api/orders/detail
       backends:
       - host: orders-detail.example.com:8080
   EOF
   ```

2. Запустите шлюз.

   ```sh
   agentgateway -f config.yaml
   ```

3. Проверьте маршруты.

   ```sh
   # Parent -> api-routes -> child-users (direct backend)
   curl -i 127.0.0.1:3000/api/users

   # Parent -> api-routes -> child-orders -> orders-routes -> grandchild-list
   curl -i 127.0.0.1:3000/api/orders/list

   # Parent -> api-routes -> child-orders -> orders-routes -> grandchild-detail
   curl -i 127.0.0.1:3000/api/orders/detail

   # Matches child-orders prefix, but no grandchild matches -> 404
   curl -i 127.0.0.1:3000/api/orders/other
   ```

## Наследование политик {#policy-inheritance}

Дочерние маршруты в цепочке делегирования наследуют политики родителя. Если дочерний маршрут задаёт политику того же типа, она имеет приоритет.

В этом примере родитель задаёт `requestHeaderModifier`, добавляющую `x-parent` ко всем запросам. Один дочерний маршрут наследует политику, другой переопределяет её собственной `requestHeaderModifier`, добавляющей другой заголовок.

1. Создайте файл конфигурации.

   ```sh
   cat > config.yaml <<'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
       protocol: HTTP
   routes:
   - name: parent-team1
     matches:
     - path:
         pathPrefix: /anything/team1
     policies:
       requestHeaderModifier:
         add:
           x-parent: from-parent
     backends:
     - routeGroup: team1-routes

   routeGroups:
   - name: team1-routes
     routes:
     - name: child-inherits
       matches:
       - path:
           pathPrefix: /anything/team1/foo
       backends:
       - host: team1-foo.example.com:8080
     - name: child-overrides
       matches:
       - path:
           pathPrefix: /anything/team1/bar
       policies:
         requestHeaderModifier:
           add:
             x-child: from-child
       backends:
       - host: team1-bar.example.com:8080
   EOF
   ```

2. Запустите шлюз.

   ```sh
   agentgateway -f config.yaml
   ```

3. Проверьте маршруты.

   ```sh
   # child-inherits: receives x-parent header from parent policy
   curl -i 127.0.0.1:3000/anything/team1/foo

   # child-overrides: receives x-child header; parent's requestHeaderModifier is overridden
   curl -i 127.0.0.1:3000/anything/team1/bar
   ```

## Ответы об ошибках {#error-responses}

Два вида некорректной конфигурации делегирования приводят к определённым ошибкам ответа, а не отклоняются при проверке конфигурации.

### Циклическое делегирование {#cyclic-delegation}

Agentgateway не допускает циклического делегирования. Если группа A делегирует группе B, а B — обратно A, agentgateway обнаруживает цикл во время выполнения и возвращает `500`. `--validate-only` не выявляет цикл: статическая проверка не следует по ссылкам `routeGroup`.

1. Создайте файл конфигурации.

   ```sh
   cat > config-cycle.yaml <<'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
       protocol: HTTP
   routes:
   - name: parent-a
     matches:
     - path:
         pathPrefix: /a
     backends:
     - routeGroup: group-a

   routeGroups:
   - name: group-a
     routes:
     - name: to-b
       matches:
       - path:
           pathPrefix: /a
       backends:
       - routeGroup: group-b
   - name: group-b
     routes:
     - name: to-a
       matches:
       - path:
           pathPrefix: /a
       backends:
       - routeGroup: group-a
   EOF
   ```

2. Запустите шлюз.

   ```sh
   agentgateway -f config-cycle.yaml
   ```

3. Проверьте маршрут.

   ```sh
   # group-a -> group-b -> group-a is a cycle -> 500
   curl -i 127.0.0.1:3000/a
   ```

### Отсутствующая группа маршрутов {#missing-route-group}

Если маршрут ссылается на несуществующую `routeGroup`, agentgateway возвращает `404`, как для пути без совпадений.

1. Создайте файл конфигурации.

   ```sh
   cat > config-missing-group.yaml <<'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   gateways:
     default:
       port: 3000
       protocol: HTTP
   routes:
   - name: parent-missing
     matches:
     - path:
         pathPrefix: /missing
     backends:
     - routeGroup: does-not-exist
   EOF
   ```

2. Запустите шлюз.

   ```sh
   agentgateway -f config-missing-group.yaml
   ```

3. Проверьте маршрут.

   ```sh
   # does-not-exist is not a defined routeGroup -> 404
   curl -i 127.0.0.1:3000/missing
   ```
