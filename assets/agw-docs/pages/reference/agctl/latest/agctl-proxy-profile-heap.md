Сбор профиля кучи в формате pprof

```
agctl proxy profile heap [resource] [flags]
```

### Примеры {#examples}

```
  agctl proxy profile heap gateway/my-gateway -o ./heap.pb.gz
  agctl proxy profile heap --local -p 15000
```

### Параметры {#options}

```
  -h, --help   help for heap
```

### Параметры, унаследованные от родительских команд {#options-inherited-from-parent-commands}

```
  -k, --kubeconfig string   kubeconfig
      --local               Profile a local agentgateway instance on localhost
  -n, --namespace string    Namespace to use when resolving resources
  -o, --output string       Output profile path
  -p, --port int            Agentgateway proxy admin port (default 15000)
```

### См. также {#see-also}

* [agctl proxy profile](../agctl-proxy-profile/)	 - Сбор профилей прокси agentgateway в формате pprof

