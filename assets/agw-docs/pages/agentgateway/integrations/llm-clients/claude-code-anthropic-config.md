1. Создайте файл конфигурации с провайдером Anthropic. Шаблон `*` в имени модели принимает любую модель. Claude Code передаёт модель в каждом запросе, поэтому закреплять конкретную модель не требуется.

   ```yaml
   cat > config.yaml << 'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: anthropic
       params:
         apiKey: "$ANTHROPIC_API_KEY"
   EOF
   ```

2. Запустите agentgateway.

   ```bash
   agentgateway -f config.yaml
   ```
