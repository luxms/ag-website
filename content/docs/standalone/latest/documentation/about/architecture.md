---
title: Архитектура
weight: 30
description: Схема расположения agentgateway между клиентами и подключёнными MCP-серверами, агентами и бэкендами OpenAPI.
---

На следующей схеме показано, как agentgateway обеспечивает взаимодействие агентов, инструментов и LLM в любой среде.

{{< reuse-image src="img/architecture.svg" srcDark="img/architecture-dark.svg" caption="Схема: agentgateway работает в разных вычислительных средах и обеспечивает взаимодействие с агентными инструментами, включая MCP-серверы, агентов и конечные точки OpenAPI." >}}