В таблице показано, как agentgateway поддерживает API разных провайдеров LLM.

| Провайдер | Chat Completions | Responses | Messages | Embeddings | Realtime | Count Tokens | Rerank |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| <img class="provider-icon-invert-dark" src="/integrations/providers/openai.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> OpenAI | ✅ | ✅ | ✅¹ | ✅ | ✅ | ✅² | - |
| <img class="provider-icon-invert-dark" src="/integrations/providers/anthropic.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Anthropic | ✅¹ | ◇ | ✅ | - | - | ✅ | - |
| <img src="/integrations/providers/bedrock.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Bedrock | ✅¹ | ✅¹ | ✅¹ | ✅¹ | - | ✅⁴ | ✅¹ |
| <img src="/integrations/providers/azure.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Azure | ✅ | ✅ | ✅¹ | ✅ | - | ✅² | ⚠️³ |
| <img src="/integrations/providers/gemini.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Gemini | ✅ | ✅¹ | ✅¹ | ✅ | - | ✅² | - |
| <img src="/integrations/providers/vertex.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Vertex AI | ✅⁴ | ◇ | ✅⁴ | ✅¹ | - | ✅⁴ | ✅¹ |
| <img class="provider-icon-invert-dark" src="/integrations/providers/copilot.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Copilot | ✅ | ✅ | ✅¹ | ◇ | - | ✅² | ⚠️³ |
| <img src="/integrations/providers/cohere.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Cohere | ✅ | ✅¹ | ✅¹ | ✅ | - | ✅² | ✅ |
| <img class="provider-icon-invert-dark" src="/integrations/providers/ollama.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Ollama | ✅ | ✅ | ✅¹ | ✅ | - | ✅² | - |
| <img class="provider-icon-invert-dark" src="/integrations/providers/baseten.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Baseten | ✅ | ✅¹ | ✅ | - | - | ✅² | - |
| <img src="/integrations/providers/cerebras.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Cerebras | ✅ | ✅¹ | ✅¹ | - | - | ✅² | - |
| <img src="/integrations/providers/deepinfra.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Deepinfra | ✅ | ✅¹ | ✅ | ✅ | - | ✅² | - |
| <img src="/integrations/providers/deepseek.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Deepseek | ✅ | ✅¹ | ✅ | - | - | ✅² | - |
| <img src="/integrations/providers/groq.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Groq | ✅ | ✅ | ✅¹ | - | - | ✅² | - |
| <img src="/integrations/providers/huggingface.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Hugging Face | ✅ | ✅ | ✅¹ | - | - | ✅² | - |
| <img src="/integrations/providers/mistral.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Mistral | ✅ | ✅¹ | ✅¹ | ✅ | - | ✅² | - |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,1.7.x,2.2.x" >}}
| <img class="provider-icon-invert-dark" src="/integrations/providers/nebius.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Nebius Token Factory | ✅ | ✅¹ | ✅¹ | ✅ | - | ✅² | - |{{< /version >}}
| <img class="provider-icon-invert-dark" src="/integrations/providers/openrouter.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> OpenRouter | ✅ | ✅ | ✅ | ✅ | - | ✅² | ✅ |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
| <img src="/integrations/providers/perplexity.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Perplexity | ◇ | ✅ | ✅¹ | - | - | ✅² | - |{{< /version >}}
| <img class="provider-icon-invert-dark" src="/integrations/providers/togetherai.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Together AI | ✅ | ✅¹ | ✅¹ | ✅ | - | ✅² | ✅ |
| <img class="provider-icon-invert-dark" src="/integrations/providers/xai.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> xAI | ✅ | ✅ | ✅¹ | - | ✅ | ✅² | - |
| <img src="/integrations/providers/fireworks.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Fireworks | ✅ | ✅ | ✅ | ✅ | - | ✅² | ✅ |{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,2.2.x" >}}
| <img src="/integrations/providers/meta.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> Meta | ✅ | ✅ | ✅ | ◇ | ◇ | ✅² | ◇ |{{< /version >}}{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x,2.2.x" >}}
| <img class="provider-icon-invert-dark" src="/integrations/providers/typesafe.svg" alt="" width="20" height="20" style="vertical-align:middle;margin-right:0.4rem;"> TypeSafe | - | - | - | - | - | - | - |{{< /version >}}

Обозначения:

| Символ | Значение                                                                        |
|--------|--------------------------------------------------------------------------------|
| ✅      | Встроенная поддержка                                                             |
| ✅¹     | Поддерживается через преобразование в Agentgateway                                         |
| ✅²     | Поддерживается с помощью локальной оценки в Agentgateway                                  |
| ⚠️³    | Передача без преобразования; зависит от провайдера и работает только с совместимой конечной точкой бэкенда |
| ✅⁴     | Поддерживается, но поведение зависит от семейства моделей или маршрута провайдера              |
| ◇      | Пока не реализовано в Agentgateway                                      |
| -      | Провайдер не предоставляет эту возможность                                        |
