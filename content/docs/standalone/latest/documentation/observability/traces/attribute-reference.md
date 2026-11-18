---
title: Справочник атрибутов спанов
weight: 20
description: "Атрибуты HTTP, генеративного ИИ и MCP, которые agentgateway добавляет в спаны по умолчанию и при выполнении условий, включая дочерние спаны вызовов политик."
aliases:
  - ../../../reference/observability/traces/
---

Каждый спан включает следующие атрибуты по умолчанию. Атрибуты протоколов, например `gen_ai.*` и `mcp.*`, появляются только при обработке соответствующего трафика. Вы можете [добавлять собственные атрибуты]({{< link-hextra path="/documentation/observability/traces/setup/#add-attributes" >}}) в спаны или [удалять стандартные]({{< link-hextra path="/documentation/observability/traces/setup/#remove-attributes" >}}).

{{< reuse "agw-docs/pages/observability/traces/attribute-reference.md" >}}
