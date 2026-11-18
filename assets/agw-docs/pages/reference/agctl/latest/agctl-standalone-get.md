Просмотр одного или нескольких ресурсов

```
agctl standalone get KIND [NAME] [flags]
```

### Параметры {#options}

```
  -h, --help            help for get
  -n, --no-metadata     Omit server-managed fields for use with apply
  -o, --output string   Output format: table, yaml, or json (default "table")
```

### Параметры, унаследованные от родительских команд {#options-inherited-from-parent-commands}

```
      --address string      Standalone agentgateway admin address
      --gateway string      Gateway name from the config file
  -k, --kubeconfig string   kubeconfig
```

### См. также {#see-also}

* [agctl standalone](../agctl-standalone/)	 - Управление agentgateway в автономном режиме

