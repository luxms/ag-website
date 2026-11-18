Создание ключа API и вывод его значения

### Описание {#synopsis}

Создание ключа API и вывод его значения. Ключ хранится в виде хеша SHA-256, и
получить его значение повторно невозможно.

Бюджеты задаются в формате AMOUNT[/WINDOW], где AMOUNT — сумма в долларах США (10usd или $10)
или количество токенов (1000000tokens), а WINDOW по умолчанию равно 30d.

```
agctl standalone keys create NAME [flags]
```

### Примеры {#examples}

```
  agctl standalone keys create alice
  agctl standalone keys create ci --model 'openai/*' --budget 5usd/24h --budget-action block
```

### Параметры {#options}

```
      --budget stringArray     Budget as AMOUNT[/WINDOW], for example 10usd/30d or 1000000tokens/24h (repeatable)
      --budget-action string   Action when a budget is exceeded: audit or block (default "audit")
  -h, --help                   help for create
      --model strings          Model pattern the key may use (repeatable; default all)
```

### Параметры, унаследованные от родительских команд {#options-inherited-from-parent-commands}

```
      --address string      Standalone agentgateway admin address
      --gateway string      Gateway name from the config file
  -k, --kubeconfig string   kubeconfig
```

### См. также {#see-also}

* [agctl standalone keys](../agctl-standalone-keys/)	 - Просмотр и создание ключей API для LLM

