Просмотр журналов запросов

### Описание {#synopsis}

Просмотр журналов запросов из базы данных автономного экземпляра agentgateway.

Без ID выводятся последние запросы, начиная с самого раннего. Если ID указан, выводится
соответствующий запрос, включая сохранённые промпт и ответ модели.

```
agctl standalone logs [ID] [flags]
```

### Примеры {#examples}

```
  agctl standalone logs
  agctl standalone logs -f --model gpt-4o
  agctl standalone logs --since 1h --status 429 --status 500
  agctl standalone logs 0198f5c2-...
```

### Параметры {#options}

```
      --attributes               Include all logged attributes
  -f, --follow                   Stream new requests as they complete
  -h, --help                     help for logs
      --limit int                Number of recent requests to show (max 500) (default 20)
      --model strings            Filter by requested model (repeatable)
  -o, --output string            Output format: table, yaml, or json (default "table")
      --provider strings         Filter by LLM provider (repeatable)
      --response-model strings   Filter by response model (repeatable)
      --since duration           Only show requests newer than a relative duration, like 5m or 1h
      --status int64Slice        Filter by HTTP status (repeatable)
      --trace-id string          Filter by trace ID
```

### Параметры, унаследованные от родительских команд {#options-inherited-from-parent-commands}

```
      --address string      Standalone agentgateway admin address
      --gateway string      Gateway name from the config file
  -k, --kubeconfig string   kubeconfig
```

### См. также {#see-also}

* [agctl standalone](../agctl-standalone/)	 - Управление agentgateway в автономном режиме

