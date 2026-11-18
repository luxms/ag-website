1. Создайте файл конфигурации с провайдером, совместимым с OpenAI. Укажите `name: "*"`, чтобы принимать имена моделей, передаваемые Claude Code. Задайте `params.model`, чтобы заменять эти имена на модель, которую обслуживает ваш бэкенд.

   ```yaml
   cat > config.yaml << 'EOF'
   # yaml-language-server: $schema={{< reuse "agw-docs/snippets/schema.md" >}}
   llm:
     models:
     - name: "*"
       provider: openAI
       params:
         model: "Qwen/Qwen3-32B"  # The model that your backend serves
         baseUrl: "http://localhost:8000/v1"  # vLLM or similar OpenAI-compatible endpoint
         apiKey: "mock-key"  # Not used for local providers, but required by config
   EOF
   ```

   Замените `Qwen/Qwen3-32B` именем модели вашего бэкенда. В `baseUrl` укажите конечную точку провайдера, совместимую с OpenAI.

2. Запустите agentgateway.

   ```bash
   agentgateway -f config.yaml
   ```
