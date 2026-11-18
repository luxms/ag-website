Импорт каталога моделей

### Описание {#synopsis}

Импорт каталога моделей.

Несколько источников объединяются по порядку: данные из последующих источников накладываются на предыдущие (например, models.dev
предоставляет цены, а aws-bedrock-mantle добавляет теги конечных точек Bedrock).

Примеры:
	agctl catalog import --out ./costs/catalog.json
	agctl catalog import --source models.dev --providers anthropic,google,openai
	agctl catalog import --source models.dev,aws-bedrock-mantle,vertex-pricing,openai-pricing --overlay ./catalog/model-catalog-overrides.yaml --out ./catalog/model-catalog.json --pretty

```
agctl catalog import [flags]
```

### Параметры {#options}

```
      --exclude-providers strings   source provider ids to omit
  -h, --help                        help for import
      --legacy                      include deprecated models (default true)
  -o, --out string                  output catalog path (default: stdout)
      --overlay string              YAML catalog to merge over imported data
      --pretty                      pretty-print the output JSON
      --providers strings           source provider ids to import (default: every provider the proxy supports)
      --source strings              import sources to merge, in order (aws-bedrock-mantle, github, models.dev, openai-pricing, vertex-pricing) (default [models.dev,aws-bedrock-mantle,vertex-pricing,openai-pricing])
```

### Параметры, унаследованные от родительских команд {#options-inherited-from-parent-commands}

```
  -k, --kubeconfig string   kubeconfig
```

### См. также {#see-also}

* [agctl catalog](../agctl-catalog/)	 - Управление каталогами моделей

