## Интенсивность рассуждений {#reasoning-effort}

Чтобы настроить рассуждения в Gemini, задайте `reasoning_effort` в запросах Chat Completions, совместимых с OpenAI. Для Gemini 2.5 и более ранних моделей `reasoning_effort` преобразуется в `thinkingConfig.thinkingBudget`. Для Gemini 3 и Gemini 4 он преобразуется в `thinkingConfig.thinkingLevel`.

| Семейство моделей | Действие `reasoning_effort` |
|--------------|-----------------------------|
| Gemini 2.5 и более ранние | Для `minimal`, `low`, `medium`, `high`, `xhigh` и `max` используются значения `thinkingBudget`. При `none` поле `thinkingConfig` не передаётся. |
| Gemini 3 | Для `minimal`, `low`, `medium`, `high`, `xhigh` и `max` используется `thinkingLevel`. При `none` поле `thinkingConfig` не передаётся. |
| Gemini 4 | Для `minimal` и `low` используется `thinkingLevel: "low"`. Для `medium` — `thinkingLevel: "medium"`. Для `high`, `xhigh` и `max` — `thinkingLevel: "high"`. При `none` поле `thinkingConfig` не передаётся. |
