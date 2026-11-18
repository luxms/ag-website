Создайте файл конфигурации с пустым разделом `llm` и запустите agentgateway в том же терминале. Без раздела `llm` веб-интерфейс не показывает страницу **LLM** > **Models**.

```sh
cat > config.yaml <<'EOF'
# yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
llm:
  models: []
EOF
agentgateway -f config.yaml
```
