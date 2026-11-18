Трассировка запросов, обрабатываемых подом agentgateway или локальным экземпляром.

### Описание {#synopsis}

Запустите отладочную трассировку agentgateway, выведите её в терминальном интерфейсе (TUI) или формате JSONL и при необходимости отправьте трассируемый запрос в под или локальный экземпляр.

```
agctl proxy trace [resource] [-- <curl args...>] [flags]
```

### Примеры {#examples}

```
  agctl proxy trace
  
  # Watch for the next request on a pod and trace it, displaying the result in a TUI
  agctl proxy trace gateway/my-gateway
  
  # Watch for the next request on a pod and trace it, displaying the result in a JSONL format
  agctl proxy trace --raw
  
  # Enable tracing and send a request to the gateway. The <host> part of the request is only used for setting the Hostname of the request,
  # and is not used for DNS resolution.
  agctl proxy trace --port 80 -- http://host/some/path
  
  # Enable tracing and send a request to the gateway running locally.
  agctl proxy trace --local --port 8080 -- http://host/some/path
  
  # Render trace JSONL from a file or stdin instead of opening a live trace.
  agctl proxy trace --file trace.jsonl
  agctl proxy trace --file - --raw
  
  # Watch for the next request matching a CEL expression.
  agctl proxy trace --expression 'request.path == "/healthz"'

  # Follow matching requests for up to 10 minutes (JSONL includes requestId).
  agctl proxy trace --follow=10m --raw --expression 'request.path == "/v1/responses"'
  
  # Enable tracing and send a request to the gateway, with some curl arguments.
  agctl proxy trace gateway/my-gateway --raw --port 80 -- http://host/some/path -H "Authorization: Bearer sk-123"
```

### Параметры {#options}

```
      --expression string      CEL expression for selecting which request to trace
  -f, --file string            Trace JSONL file to render, or - for stdin
      --follow duration[=5s]   Continue tracing matching requests for this duration (maximum 1h) (default 5s)
  -h, --help                   help for trace
      --local                  Trace against a local agentgateway instance on 127.0.0.1
  -n, --namespace string       Namespace to use when resolving resources
      --port int               Gateway listener port to use when triggering a request
      --proxy-admin-port int   Agentgateway admin port (default 15000)
      --raw                    Print trace events as JSONL instead of opening the TUI
```

### Параметры, унаследованные от родительских команд {#options-inherited-from-parent-commands}

```
  -k, --kubeconfig string   kubeconfig
```

### См. также {#see-also}

* [agctl proxy](../agctl-proxy/)	 - Просмотр состояния и управление прокси agentgateway

