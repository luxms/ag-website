При аутентификации шлюза в Azure AI Foundry по токену Microsoft Entra ID, например при неявной аутентификации, с управляемым удостоверением или удостоверением рабочей нагрузки, Azure проверяет роли этого удостоверения на ресурсе Foundry. Для ключей API роли Azure не проверяются. Встроенные роли, например `Foundry User` (ранее `Azure AI User`) и `Cognitive Services User`, разрешают все операции с данными ресурса, включая агентов, дообучение, файлы и оценку. Чтобы разрешить удостоверению только запросы шлюза, создайте пользовательскую роль.

Роль из следующей инструкции разрешает запросы Chat Completions и Claude. Она не разрешает запросы других типов, например Responses или эмбеддинги.

{{< version exclude-if="1.0.x,1.1.x,1.2.x,1.3.x,1.4.x,1.5.x,1.6.x" >}}
Роль также не разрешает запросы Decisions и SystemOne. Для Azure AI Foundry шлюз отправляет их на `https://{resourceName}.cognitiveservices.azure.com` с токеном для области действия `https://cognitiveservices.azure.com/.default`. Эта настройка здесь не описывается.
{{< /version >}}

1. Сохраните следующее определение пользовательской роли в файл, например `foundry-inference-role.json`. Замените `<subscription-id>` идентификатором подписки Azure.

   ```json
   {
     "Name": "agentgateway Foundry Inference",
     "IsCustom": true,
     "Description": "Least-privilege inference for agentgateway against an Azure AI Foundry resource",
     "Actions": [],
     "NotActions": [],
     "DataActions": [
       "Microsoft.CognitiveServices/accounts/AIServices/providers/action",
       "Microsoft.CognitiveServices/accounts/OpenAI/deployments/chat/completions/action"
     ],
     "NotDataActions": [],
     "AssignableScopes": ["/subscriptions/<subscription-id>"]
   }
   ```

   У роли нет разрешений плоскости управления (`Actions`), поскольку шлюз не обращается к Azure Resource Manager для получения списка развёртываний, чтения ключей или ресурса. Шлюз отправляет запросы на `https://{resourceName}.services.ai.azure.com` с токеном для области действия `https://ai.azure.com/.default`. В таблице показано, какое разрешение плоскости данных (`DataActions`) требуется для каждого типа запроса.

   | Тип запроса | Путь на стороне провайдера | Операция с данными |
   | -- | -- | -- |
   | Chat Completions | `/api/projects/{projectName}/openai/v1/chat/completions` | `Microsoft.CognitiveServices/accounts/OpenAI/deployments/chat/completions/action` |
   | Подсчёт токенов Claude | `/anthropic/v1/messages/count_tokens` | `Microsoft.CognitiveServices/accounts/AIServices/providers/action` |
   | Claude Messages | `/anthropic/v1/messages` | `Microsoft.CognitiveServices/accounts/AIServices/providers/action` |

   Если `projectName` не задан, шлюз подставляет имя ресурса вместо имени проекта в путь Chat Completions.

2. Создайте пользовательскую роль.

   ```sh
   az role definition create --role-definition foundry-inference-role.json
   ```

3. Назначьте пользовательскую роль удостоверению, которое использует шлюз. Область назначения — ресурс Foundry целиком. Пути Claude относятся к ресурсу и не содержат проект в URL, поэтому роль, назначенная только на проект, может не разрешить запросы Claude. Для управляемого удостоверения используйте его идентификатор субъекта, также называемый идентификатором объекта.

   ```sh
   az role assignment create \
     --assignee-object-id <identity-principal-id> \
     --assignee-principal-type ServicePrincipal \
     --role "agentgateway Foundry Inference" \
     --scope "/subscriptions/<subscription-id>/resourceGroups/<resource-group>/providers/Microsoft.CognitiveServices/accounts/<resource-name>"
   ```

   Применение назначений ролей может занять несколько минут.

4. Отправьте через шлюз запрос каждого используемого типа, в том числе Claude Messages. При ошибке `401` найдите тип запроса в таблице на шаге 1. Проверьте, что роль разрешает операцию с данными для этого типа и назначена на уровне ресурса Foundry, как описано в шаге 3. В сообщении об ошибке может быть указана недостающая операция.

Подробнее см. [Управление доступом на основе ролей для Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry) и [Пользовательские роли Azure](https://learn.microsoft.com/azure/role-based-access-control/custom-roles).
