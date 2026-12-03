|Field|Type|Description|
|-|-|-|
|`config`|object|config defines top-level settings for DNS, admin, networking, observability, and session<br>management. Unlike other sections, these are applied only at startup, except modelCatalog and<br>standardAttributes, which are dynamically reloaded.|
|`config.enableIpv6`|boolean|Enable IPv6 address resolution and binding. Defaults to true.|
|`config.dns`|object|DNS resolver settings.|
|`config.dns.lookupFamily`|enum|Controls which IP address families the DNS resolver will query for<br>upstream connections.<br>Accepted values: All, Auto, V4Preferred, V4Only, V6Only.<br>Defaults to Auto (IPv4-only when enableIpv6 is false, both when true).|
|`config.dns.edns0`|boolean|Whether to enable EDNS0 (Extension Mechanisms for DNS) in the resolver.<br>When `None`, the system-provided resolver setting is preserved.<br>Can also be set via the `DNS_EDNS0` environment variable.|
|`config.dns.maxTtl`|string|Maximum interval between DNS refreshes, regardless of the TTL returned by the server.<br>Useful when upstream IPs change faster than their advertised TTL. Zero disables caching.|
|`config.localXdsPath`|string|Local XDS path. If not specified, the current configuration file will be used.|
|`config.modelCatalog`|[]object|Model cost catalog sources; entries are merged in order, with later entries taking precedence.|
|`config.modelCatalog[].file`|string|Path to a file on disk containing the model cost catalog.|
|`config.modelCatalog[].inline`|object|Model cost catalog provided inline as structured data.|
|`config.modelCatalog[].inline.metadata`|object|Identifies a generated base catalog and when its contents last changed.|
|`config.modelCatalog[].inline.metadata.source`|string|Legacy provenance field retained for compatibility with older generated catalogs.|
|`config.modelCatalog[].inline.metadata.generatedAt`|string|Time the generated catalog contents last changed.|
|`config.modelCatalog[].inline.providers`|object|Map of provider name to its supported models and pricing.|
|`config.modelCatalog[].inline.providers.*.models`|object|Map of model ID to its pricing rates and tiers.|
|`config.modelCatalog[].inline.providers.*.models.*.name`|string|Human-readable display name.|
|`config.modelCatalog[].inline.providers.*.models.*.status`|string|Lifecycle stage (alpha, beta, deprecated); absent means generally available.|
|`config.modelCatalog[].inline.providers.*.models.*.released`|string|Release date, as YYYY-MM-DD or YYYY-MM.|
|`config.modelCatalog[].inline.providers.*.models.*.endpoints`|[]string|Client endpoints the model serves; absent means a chat model.|
|`config.modelCatalog[].inline.providers.*.models.*.rates`|object|Base pricing rates for this model.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.input`|string|Cost per 1M input (prompt) tokens.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.output`|string|Cost per 1M output (completion) tokens.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.cacheRead`|string|Cost per 1M tokens read from cache.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.cacheWrite`|string|Cost per 1M tokens written to cache.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.cacheWriteDetails`|object|Cost per 1M tokens written to cache, keyed by non-default TTL (`1h`, `12h`). TTLs not set fall back to cacheWrite.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.reasoning`|string|Cost per 1M reasoning tokens. Falls back to the output rate if unset.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.inputAudio`|string|Cost per 1M input audio tokens. Falls back to the input rate if unset.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.outputAudio`|string|Cost per 1M output audio tokens. Falls back to the output rate if unset.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.perPage`|string|Cost per page, for document/OCR models.|
|`config.modelCatalog[].inline.providers.*.models.*.rates.perAudioMinute`|string|Cost per minute of input audio, for models billed by duration (such as `whisper-1`).|
|`config.modelCatalog[].inline.providers.*.models.*.tiers`|[]object|Pricing rules ordered by increasing context threshold within each service tier.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].contextOver`|integer|Context-token threshold above which this rule applies. Defaults to zero.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].serviceTier`|enum|Normalized served service tier; absent matches any service tier.<br>Possible values: `standard`, `flex`, `priority`, `reserved`, `ultrafast`, `fast`.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates`|object|Pricing rates for this tier, overlaid on the base model rates.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.input`|string|Cost per 1M input (prompt) tokens.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.output`|string|Cost per 1M output (completion) tokens.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.cacheRead`|string|Cost per 1M tokens read from cache.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.cacheWrite`|string|Cost per 1M tokens written to cache.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.cacheWriteDetails`|object|Cost per 1M tokens written to cache, keyed by non-default TTL (`1h`, `12h`). TTLs not set fall back to cacheWrite.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.reasoning`|string|Cost per 1M reasoning tokens. Falls back to the output rate if unset.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.inputAudio`|string|Cost per 1M input audio tokens. Falls back to the input rate if unset.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.outputAudio`|string|Cost per 1M output audio tokens. Falls back to the output rate if unset.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.perPage`|string|Cost per page, for document/OCR models.|
|`config.modelCatalog[].inline.providers.*.models.*.tiers[].rates.perAudioMinute`|string|Cost per minute of input audio, for models billed by duration (such as `whisper-1`).|
|`config.modelCatalog[].inline.providers.*.models.*.tags`|[]string|Freeform capability/routing tags for this model.|
|`config.modelCatalog[].inline.providers.*.models.*.limits`|object|Token limits.|
|`config.modelCatalog[].inline.providers.*.models.*.limits.context`|integer|Total context window, shared by input and output.|
|`config.modelCatalog[].inline.providers.*.models.*.limits.input`|integer|Maximum input tokens, when tighter than the context window allows.|
|`config.modelCatalog[].inline.providers.*.models.*.limits.output`|integer|Maximum output tokens.|
|`config.modelCatalog[].inline.providers.*.models.*.modalities`|object|Supported input and output modalities.|
|`config.modelCatalog[].inline.providers.*.models.*.modalities.input`|[]string|Input modalities, such as text, image, pdf, audio, or video.|
|`config.modelCatalog[].inline.providers.*.models.*.modalities.output`|[]string|Output modalities, such as text, image, audio, or video.|
|`config.modelCatalog[].inline.providers.*.models.*.capabilities`|object|Supported features. Absent fields are unknown.|
|`config.modelCatalog[].inline.providers.*.models.*.capabilities.reasoning`|boolean|Whether the model supports reasoning.|
|`config.modelCatalog[].inline.providers.*.models.*.capabilities.structuredOutput`|boolean|Whether the model supports JSON Schema structured outputs.|
|`config.modelCatalog[].inline.providers.*.models.*.capabilities.toolCall`|boolean|Whether the model supports tool calling.|
|`config.modelCatalog[].inline.providers.*.models.*.capabilities.temperature`|boolean|Whether the model accepts the temperature parameter.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning`|object|How reasoning can be controlled.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning.toggle`|boolean|Whether reasoning can be turned on and off.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning.effort`|[]string|Accepted effort levels.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning.budgetTokens`|object|Accepted reasoning token budget range.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning.budgetTokens.min`|integer|Minimum reasoning token budget.|
|`config.modelCatalog[].inline.providers.*.models.*.reasoning.budgetTokens.max`|integer|Maximum reasoning token budget.|
|`config.database`|object|Primary database used by local runtime features. Request logs are also stored here unless<br>`config.logging.database` sets its own `url` or `enabled: false`.|
|`config.database.url`|string|Connection URL for the database. A postgres:// or postgresql:// URL uses Postgres; any other value is treated as a SQLite database.|
|`config.database.maxConnections`|integer|Maximum number of connections to open in this database's connection pool. Defaults to 5.<br>When the request log and config stores have matching database settings, they share one pool<br>with this limit.|
|`config.storage`|object|Controls whether UI-managed configuration is written to the config file or a DB overlay.|
|`config.storage.mode`|enum|Possible values: `file`, `hybrid`, `readOnly`.|
|`config.fileAccess`|object|Restricts which resource files configuration API validation and xDS backend TLS may use.<br>The longest matching prefix wins. A tie goes to `deny`.|
|`config.fileAccess.allow`|[]string|Absolute path prefixes to allow. An empty list allows any path that passes the deny rules.|
|`config.fileAccess.deny`|[]string|Absolute path prefixes to deny alongside the default prefixes `/dev`, `/proc`, and `/sys`.|
|`config.caAddress`|string|Address of the Certificate Authority used to issue SPIFFE certificates.|
|`config.caAuthToken`|string|Authentication token for communicating with the Certificate Authority.|
|`config.xdsAddress`|string|Address of the xDS control plane used for dynamic configuration.|
|`config.xdsAuthToken`|string|Authentication token for communicating with the xDS control plane.|
|`config.spiffe`|object|Local SPIFFE Workload API configuration<br>When set, listeners and backends may source their TLS identity from SPIFFE.|
|`config.spiffe.endpoint`|string|SPIFFE Workload API Endpoint (e.g. `unix:///run/spire/agent.sock`).|
|`config.namespace`|string|Kubernetes namespace for this gateway instance.|
|`config.gateway`|string|Name of this gateway. Required when xDS is configured.|
|`config.trustDomain`|string|SPIFFE trust domain for this gateway.|
|`config.additionalTrustDomains`|string|Comma-separated list of additional SPIFFE trust domains accepted on inbound HBONE<br>connections. The local trust_domain is always implicitly included.|
|`config.skipValidateTrustDomain`|boolean|When true, skip SPIFFE trust-domain verification on inbound HBONE connections.|
|`config.serviceAccount`|string|Kubernetes service account for this gateway, used in its SPIFFE identity.|
|`config.clusterId`|string|Identifier for the cluster this gateway runs in. Defaults to "Kubernetes".|
|`config.network`|string|Network name for this gateway, used for locality-aware routing.|
|`config.adminAddr`|string|Admin UI address in the format "ip:port", "localhost:port", "unix:/path/to/socket", or "off"|
|`config.standardAttributes`|object|Standard request log attributes populated for database-backed local runtime features.|
|`config.standardAttributes.user`|string|CEL expression used to populate the `agentgateway.user` request log attribute.|
|`config.standardAttributes.group`|string|CEL expression used to populate the `agentgateway.group` request log attribute.|
|`config.standardAttributes.session`|string|CEL expression identifying the session a request belongs to, exposed to CEL as `request.agent.session`.<br>If unset, or if the expression fails, the session is detected from well-known agent headers<br>such as `x-claude-code-session-id`. Return `null` to mark the request as having no session.|
|`config.statsAddr`|string|Stats/metrics server address in the format "ip:port", "localhost:port", "unix:/path/to/socket", or "off"|
|`config.histograms`|enum|Histogram representation to collect. Native histograms are exposed only through the<br>Prometheus protobuf format. Defaults to classic.<br>Possible values: `classic`, `native`, `both`.|
|`config.readinessAddr`|string|Readiness probe server address in the format "ip:port", "localhost:port", "unix:/path/to/socket", or "off"|
|`config.session`|object|Configuration for stateful session management|
|`config.session.key`|string|The AES-256-GCM session protection key to be used for session tokens.<br>If not set, a key is generated when the config file or database is writable.<br>Set to `disabled` to leave sessions unencrypted.<br>For example, generated via `openssl rand -hex 32`.|
|`config.mcp`|object|MCP gateway settings.|
|`config.mcp.sessionTtl`|string|Time to live for MCP sessions before they are closed automatically. Defaults to 30 minutes.|
|`config.sensitiveHeaders`|[]string|Additional request headers whose values should be redacted from trace and debug output.|
|`config.customFunctions`|string|Custom CEL functions available to all CEL expressions. These can define re-usable snippets that<br>can be used in any expressions.<br>Configure as a block string containing one or more definitions, for example:<br>`customFunctions: |`<br>`  isInternal() { request.headers["x-env"] == "internal" }`<br>`  this.joined(prefix, parts...) { prefix + this + parts.join("") }`|
|`config.connectionTerminationDeadline`|string|Maximum time to wait for connections to close gracefully during shutdown.|
|`config.connectionMinTerminationDeadline`|string|Minimum time to allow for graceful connection termination. Defaults to zero.|
|`config.workerThreads`|string|Number of worker threads for the async runtime. Accepts a number or a string such as "auto".|
|`config.tracing`|object|Distributed tracing configuration.|
|`config.tracing.otlpEndpoint`|string|OTLP collector endpoint URL for exporting traces.|
|`config.tracing.headers`|object|HTTP headers to include on OTLP trace exports, such as authentication headers.|
|`config.tracing.otlpProtocol`|enum|OTLP transport protocol: `grpc` or `http`.<br>Possible values: `grpc`, `http`.|
|`config.tracing.fields`|object|Custom fields to add to or remove from trace spans.|
|`config.tracing.fields.remove`|[]string|Field names to remove from log entries.|
|`config.tracing.fields.add`|object|Map of field name to a CEL expression that computes the value to add to logs.|
|`config.tracing.randomSampling`|string|Expression to determine the amount of *random sampling*.<br>Random sampling will initiate a new trace span if the incoming request does not have a trace already.<br>This should evaluate to either a float between 0.0-1.0 (0-100%) or true/false.<br>This defaults to 'false'.|
|`config.tracing.clientSampling`|string|Expression to determine the amount of *client sampling*.<br>Client sampling determines whether to initiate a new trace span if the incoming request does have a trace already.<br>This should evaluate to either a float between 0.0-1.0 (0-100%) or true/false.<br>This defaults to 'true'.|
|`config.tracing.path`|string|OTLP path. Default is /v1/traces|
|`config.logging`|object|Logging configuration, including filter, level, format, and custom fields.|
|`config.logging.filter`|string|CEL expression that selects which requests are logged.|
|`config.logging.fields`|object|Custom fields to add to or remove from log entries.|
|`config.logging.fields.remove`|[]string|Field names to remove from log entries.|
|`config.logging.fields.add`|object|Map of field name to a CEL expression that computes the value to add to logs.|
|`config.logging.level`|string|Log level: a single level (e.g. `info`), a comma-separated string of per-module levels (e.g. `info,agent_core=trace`), or a list of per-module levels (e.g. `[info, agent_core=trace]`).|
|`config.logging.format`|enum|Log output format: `text` or `json`.<br>Possible values: `text`, `json`.|
|`config.logging.database`|object|Request log database. When omitted (or null), request logs are stored in `config.database`<br>if it is set. Set `enabled: false` to turn off request log storage.|
|`config.logging.database.enabled`|boolean|Store request logs in a database. When omitted, request logs are stored if either `url` or<br>`config.database.url` is set, and otherwise not. When true, one of them is required. When<br>false, no request log store is started, even if `config.database` is set.|
|`config.logging.database.url`|string|Connection URL for the request log database. A postgres:// or postgresql:// URL uses Postgres; any other value is treated as a SQLite database.<br>Defaults to `config.database`.|
|`config.logging.database.maxConnections`|integer|Maximum number of connections to open in this database's connection pool. Defaults to 5.<br>Can only be set together with `url`. Without a `url`, the `config.database` pool and its limit<br>are used. With a `url`, the pool is shared only when both `url` and `maxConnections` match<br>`config.database`.|
|`config.metrics`|object|Metrics configuration, including metric removal and custom fields.|
|`config.metrics.remove`|[]string|Metric names to exclude from collection.|
|`config.metrics.fields`|object|Custom fields to add to all metrics. Values are not bounded; each distinct value creates a<br>new time series.|
|`config.metrics.fields.add`|object|Map of field name to a CEL expression that computes the value to add to metrics.|
|`config.backend`|object|Configuration for upstream connections, including keepalives, timeouts, and pooling.|
|`config.backend.keepalives`|object|TCP keepalive configuration for upstream connections.|
|`config.backend.keepalives.enabled`|boolean|Enable TCP keepalive probes on backend connections. Defaults to true.|
|`config.backend.keepalives.time`|string|Idle time before the first keepalive probe is sent.|
|`config.backend.keepalives.interval`|string|Time between successive keepalive probes.|
|`config.backend.keepalives.retries`|integer|Number of unacknowledged probes before the connection is considered dead.|
|`config.backend.connectTimeout`|string|Maximum time to wait when establishing a connection to an upstream. Defaults to 11 seconds.|
|`config.backend.poolIdleTimeout`|string|The maximum duration to keep an idle connection alive.|
|`config.backend.poolMaxSize`|integer|The maximum number of connections allowed in the pool, per hostname. If set, this will limit<br>the total number of connections kept alive to any given host.<br>Note: excess connections will still be created, they will just not remain idle.<br>If unset, there is no limit|
|`config.backend.h2KeepaliveInterval`|string|Interval between HTTP/2 PING frames sent to upstream connections for liveness detection.<br>PINGs are sent even on idle connections to proactively evict dead connections from the pool.<br>Disabled by default ("0s"). Note: many gRPC servers enforce a minimum ping interval<br>and will reject connections that ping more frequently.|
|`config.backend.h2KeepaliveTimeout`|string|Timeout waiting for a PING ACK before considering the connection dead and closing it.<br>Only applies when h2_keepalive_interval is set. Defaults to 5s.|
|`config.backend.allowDynamicLoopback`|boolean|Allow dynamic backends to connect to loopback and link-local addresses (such as cloud<br>metadata servers). Disabled by default, as this lets requests reach services local to the<br>gateway.|
|`config.callouts`|object|Configuration for calls the gateway makes on its own behalf, such as cloud provider credential<br>fetches, JWKS fetches, OIDC discovery, and external authorization.|
|`config.callouts.tunnel`|object|HTTP proxy to tunnel callouts through. If unset, the `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`,<br>and `NO_PROXY` environment variables are used.<br>Callouts to backends with their own tunnel policy, Kubernetes services, and loopback or<br>link-local addresses (such as cloud metadata servers) are sent directly.|
|`config.callouts.tunnel.url`|string|URL of the proxy, for example `http://proxy.example.com:3128`.|
|`config.callouts.tunnel.noProxy`|[]string|Destinations that bypass the proxy, using `NO_PROXY` syntax: hostnames (matching subdomains),<br>IP addresses, CIDRs, or `*`.|
|`config.hbone`|object|HBONE (HTTP/2 CONNECT tunnel) protocol configuration.|
|`config.hbone.windowSize`|integer|HTTP/2 per-stream flow-control window size in bytes. Defaults to 4 MiB.|
|`config.hbone.connectionWindowSize`|integer|HTTP/2 connection-level flow-control window size in bytes. Defaults to 16 MiB.|
|`config.hbone.frameSize`|integer|HTTP/2 maximum frame size in bytes. Defaults to 1 MiB.|
|`config.hbone.poolMaxStreamsPerConn`|integer|Maximum concurrent streams per pooled connection. Defaults to 100.|
|`config.hbone.poolUnusedReleaseTimeout`|string|Duration after which unused pooled connections are released.|

