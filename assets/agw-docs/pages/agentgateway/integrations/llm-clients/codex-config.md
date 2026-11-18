1. Создайте файл конфигурации.

   ```yaml
   cat > config.yaml << 'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         apiKey: "$OPENAI_API_KEY"
   EOF
   ```

2. Запустите agentgateway.

   ```bash
   agentgateway -f config.yaml
   ```
