Сбор профилей прокси agentgateway в формате pprof

### Описание {#synopsis}

Сбор профилей CPU или кучи в формате pprof через административную конечную точку прокси agentgateway.

### Параметры {#options}

```
  -h, --help               help for profile
      --local              Profile a local agentgateway instance on localhost
  -n, --namespace string   Namespace to use when resolving resources
  -o, --output string      Output profile path
  -p, --port int           Agentgateway proxy admin port (default 15000)
```

### Параметры, унаследованные от родительских команд {#options-inherited-from-parent-commands}

```
  -k, --kubeconfig string   kubeconfig
```

### См. также {#see-also}

* [agctl proxy](../agctl-proxy/)	 - Просмотр состояния и управление прокси agentgateway
* [agctl proxy profile cpu](../agctl-proxy-profile-cpu/)	 - Сбор профиля CPU в формате pprof
* [agctl proxy profile heap](../agctl-proxy-profile-heap/)	 - Сбор профиля кучи в формате pprof

