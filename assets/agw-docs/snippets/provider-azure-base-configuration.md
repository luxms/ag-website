| Параметр | Описание |
|---------|-------------|
| `ai.name` | Имя провайдера LLM для этого AI-бэкенда. |
| `ai.provider.azure.resourceName` | Имя ресурса Azure, используемое для построения имени хоста конечной точки. |
| `ai.provider.azure.resourceType` | Тип конечной точки: `foundry` для Azure AI Foundry или `openAI` для Azure OpenAI Service. |
| `ai.provider.azure.projectName` | Имя проекта Foundry. Необязательное поле. По умолчанию используется `resourceName`. |
| `ai.provider.azure.model` | Необязательное указание модели для запросов. Если задано, любые модели в запросе заменяются. Если не задано, запрос должен содержать модель для использования. |
