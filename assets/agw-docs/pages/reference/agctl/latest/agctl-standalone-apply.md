Применение ресурсов из YAML или JSON

### Описание {#synopsis}

Применение ресурсов из YAML или JSON.

У каждого ресурса есть тип kind и содержимое value, например:

  kind: llm.model
  value:
    name: llama
    provider: ollama
    params:
      model: llama3

```
agctl standalone apply -f FILENAME [flags]
```

### Параметры {#options}

```
  -f, --filename string   YAML or JSON file (use - for stdin)
  -h, --help              help for apply
```

### Параметры, унаследованные от родительских команд {#options-inherited-from-parent-commands}

```
      --address string      Standalone agentgateway admin address
      --gateway string      Gateway name from the config file
  -k, --kubeconfig string   kubeconfig
```

### См. также {#see-also}

* [agctl standalone](../agctl-standalone/)	 - Управление agentgateway в автономном режиме

