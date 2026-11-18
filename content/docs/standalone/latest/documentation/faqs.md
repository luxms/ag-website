---
title: Частые вопросы
weight: 200
description: "Ответы на частые вопросы о возможностях, конфигурации и развёртывании agentgateway."
prev: /docs/reference
---

Ознакомьтесь с ответами на частые вопросы об agentgateway.

## Что такое MCP и A2A? {#what-are-mcp-and-a2a}

{{< reuse "agw-docs/snippets/about-mcp-a2a.md" >}}

## Какие задачи не решают MCP и A2A? {#what-do-mcp-and-a2a-not-solve-for}

{{< reuse "agw-docs/snippets/about-mcp-challenges.md" >}}

## В чём проблема традиционных API-шлюзов и шлюзов ИИ? {#whats-the-problem-with-traditional-api-and-ai-gateways}

{{< reuse "agw-docs/snippets/about-traditional-gw.md" >}}

## Что такое agentgateway и зачем его использовать? {#what-is-agentgateway-and-why-do-i-want-to-use-it}

{{< reuse "agw-docs/snippets/about-agw.md" >}}

{{< reuse "agw-docs/snippets/key-benefits.md" >}}

## Как развернуть agentgateway в Kubernetes? {#how-do-i-deploy-agentgateway-on-kubernetes}

Agentgateway включает встроенный контроллер Kubernetes, который позволяет использовать [Kubernetes Gateway API](https://gateway-api.sigs.k8s.io/) для создания и настройки прокси agentgateway.

Подробнее см. в [документации agentgateway для Kubernetes](https://agentgateway.dev/docs/kubernetes/).

## Чем agentgateway отличается от kagent? {#whats-the-difference-between-agentgateway-and-kagent}

Agentgateway управляет взаимодействием агентов с инструментами, другими агентами и LLM, обеспечивая безопасный и надёжный обмен данными между компонентами. При этом MCP-серверы, инструменты и агенты, к которым нужен доступ, должны уже существовать в вашей среде.

Здесь помогает [kagent](https://kagent.dev). С kagent вы можете быстро разрабатывать, собирать и запускать MCP-серверы и агентов непосредственно в Kubernetes. Kagent автоматизирует сложные операции DevOps и платформенной инженерии с помощью готовых агентов и инструментов, интеллектуальных рабочих процессов и встроенных средств диагностики.

Вместе kagent и agentgateway предоставляют все инструменты для создания масштабируемой, надёжной и безопасной среды агентного ИИ, готовой к промышленной эксплуатации.

## По какой лицензии распространяется agentgateway? {#what-license-is-agentgateway-under}

Проект agentgateway использует [лицензию Apache 2.0](https://www.apache.org/licenses/).

## Какие есть способы установки? {#what-are-the-installation-options}

{{< reuse "agw-docs/snippets/standalone-k8s-modes.md" >}}

## Каков план развития проекта? {#what-is-the-project-roadmap}

Проект agentgateway объединяет задачи в этапы для каждого релиза. Подробнее см. по следующим ссылкам:
* [Задачи](https://github.com/agentgateway/agentgateway/issues)
* [Этапы](https://github.com/agentgateway/agentgateway/milestones)
* [Доска проекта](https://github.com/orgs/agentgateway/projects/1)

## Где найти список изменений? {#where-is-the-changelog}

Список изменений входит в описание каждого [релиза на GitHub](https://github.com/agentgateway/agentgateway/releases/).

## Как сообщить об уязвимости? {#how-do-i-report-a-security-vulnerability}

Сообщайте об уязвимостях конфиденциально, [создавая уведомление безопасности GitHub](https://github.com/agentgateway/agentgateway/security/advisories/new). Команда безопасности agentgateway рассматривает каждое сообщение конфиденциально. Не сообщайте об уязвимостях в публичных задачах GitHub. Если вы не уверены, является ли проблема уязвимостью, сообщите о ней конфиденциально.

Подробнее см. в [политике безопасности agentgateway](https://github.com/agentgateway/agentgateway/security/policy). Информацию об уже раскрытых проектом уязвимостях см. в [опубликованных уведомлениях безопасности](https://github.com/agentgateway/agentgateway/security/advisories).

## Есть ли корпоративное ПО на основе agentgateway? {#is-there-enterprise-software-that-is-based-on-agentgateway}

{{< cards >}}
  {{< card link="https://www.solo.io/products/agentgateway" title="Solo Enterprise for agentgateway" icon="external-link">}}
{{< /cards >}}

## Куда обратиться с другими вопросами об agentgateway? {#what-if-i-have-more-questions-about-agentgateway}

Присоединяйтесь к еженедельной [встрече сообщества](https://github.com/agentgateway/agentgateway?tab=readme-ov-file#community-meetings) agentgateway или общайтесь с сообществом agentgateway в [Discord](https://discord.com/invite/y9efgEmppm).


