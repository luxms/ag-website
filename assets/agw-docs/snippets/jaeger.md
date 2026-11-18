Используйте [`docker compose`](https://docs.docker.com/compose/install/linux/), чтобы запустить Jaeger со следующими компонентами:
* Коллектор OpenTelemetry, который получает трассировки от agentgateway и передаёт их в Jaeger. Коллектор доступен по адресу `http://localhost:4317`.
* Агент Jaeger, который получает собранные трассировки. Агент доступен по адресу `http://localhost:14268`.
* Веб-интерфейс Jaeger, доступный по адресу `http://localhost:16686`.

Порядок создания экземпляра Jaeger:
1. Создайте файл конфигурации коллектора OpenTelemetry в текущем каталоге. Файл Compose на следующем шаге монтирует его в контейнер коллектора. Оба файла взяты из каталога [`examples/mcp-telemetry`](https://github.com/agentgateway/agentgateway/tree/main/examples/mcp-telemetry) репозитория agentgateway.

   ```sh
   cat > otel-collector-config.yaml <<'EOF'
   {{< github url="https://agentgateway.dev/examples/mcp-telemetry/otel-collector-config.yaml" >}}
   EOF
   ```

2. Запустите контейнеры Jaeger и коллектора.

   ```sh
   docker compose -f - up -d <<EOF
   {{< github url="https://agentgateway.dev/examples/mcp-telemetry/docker-compose.yaml" >}}
   EOF
   ```
