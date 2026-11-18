---
title: Проверка по схеме
weight: 1
description: Настройка IDE или редактора для проверки YAML agentgateway по JSON-схеме.
---

Многие интегрированные среды разработки (IDE) и редакторы поддерживают проверку файла конфигурации автономного agentgateway по схеме.

## Проверка по схеме из `main` по умолчанию {#default-schema-validation-off-main}

Примеры в документации используют следующую схему, которая перенаправляет к конфигурации agentgateway в ветке `main`.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
```

## Проверка по схеме конкретной версии {#version-specific-schema-validation}

В следующей схеме замените `$VERSION` на используемую версию agentgateway, например `{{< reuse "agw-docs/versions/n-patch.md" >}}`.

```yaml
# yaml-language-server: $schema=https://raw.githubusercontent.com/agentgateway/agentgateway/refs/tags/$VERSION/schema/config.json
```

Например:

```yaml
# yaml-language-server: $schema=https://raw.githubusercontent.com/agentgateway/agentgateway/refs/tags/v0.12.0/schema/config.json
```
