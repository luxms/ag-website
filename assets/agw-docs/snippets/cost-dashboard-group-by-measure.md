В поле **Group by** выберите, по какому признаку сгруппировать трафик:

- **Model** — расходы по моделям (`gen_ai_request_model` и `gen_ai_response_model`).
- **Provider** — расходы по провайдерам, например OpenAI, Anthropic, Google или Bedrock (`gen_ai_provider_name`).
- **User** — расходы по пользователям (`agentgateway_user`).
- **Group** — расходы по командам или группам (`agentgateway_group`).
- **User agent** — расходы по клиентам, например Cursor, Claude Code или `openai-python` (`user_agent_name`).

В поле **Measure** выберите токены, стоимость или запросы, чтобы посмотреть выбранную группировку с нужным показателем. Выберите **Cost**, чтобы увидеть понесённые расходы в долларах.
