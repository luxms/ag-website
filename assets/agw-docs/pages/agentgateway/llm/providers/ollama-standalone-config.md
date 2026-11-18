Создайте файл конфигурации для маршрутизации запросов к локальному экземпляру Ollama.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  port: 3000
  models:
  - name: "ollama/*"
    provider: ollama
    params:
      model: llama3.2
```

{{% reuse "agw-docs/snippets/review-table.md" %}}

| Параметр | Описание |
|---------|-------------|
| `provider: ollama` | Использует встроенный провайдер Ollama вместо прежнего способа подключения через совместимость с `openAI`. |
| `params.model` | Задаёт модель Ollama по умолчанию. Эта модель уже должна быть доступна в локальном экземпляре Ollama. |
| `params.baseUrl` | Необязательное переопределение нестандартной конечной точки Ollama. Если поле не задано, agentgateway использует `http://localhost:11434/v1`. |
| `name: "ollama/*"` | Соответствует любому запрошенному имени модели с префиксом `ollama/`, например `ollama/llama3.2`. |

Если Ollama доступен не по адресу `http://localhost:11434/v1`, переопределите базовый URL, а не хост.

```yaml
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  port: 3000
  models:
  - name: "ollama/*"
    provider: ollama
    params:
      model: llama3.2
      baseUrl: http://192.168.1.20:11434/v1
```

Запустите agentgateway:

```sh
agentgateway -f config.yaml
```
