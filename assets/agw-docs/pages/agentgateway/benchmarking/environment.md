## Тестовое окружение {#test-environment}

Эта {{< gloss "Benchmark campaign" >}}серия тестов{{< /gloss >}} сравнивает маршрутизацию agentgateway на основе EPP с обычным Kubernetes Service на восьми серверах моделей vLLM. Базовый Kubernetes Service использует балансировку Service без [EPP](https://llm-d.ai/docs/architecture/router#llm-d-endpoint-picker-epp) или [оценки](https://llm-d.ai/docs/architecture/router/configuration#plugins) для маршрутизации запросов инференса к конечной точке сервера моделей.

Используется [эталонный профиль] (https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/suites/llm-d-benchmark/references/optimized-baseline-qwen3-32b-h100-v0.9.yaml) `optimized-baseline-qwen3-32b-h100-v0.9`, основанный на [Optimized Baseline](https://llm-d.ai/docs/well-lit-paths/foundations/optimized-baseline) llm-d. {{< gloss "Benchmark treatment" >}}Варианты{{< /gloss >}} agentgateway выбирают конечные точки серверов моделей с помощью приблизительного учёта близости кэша префиксов и оценки токенной нагрузки.

Если вас интересуют тесты для других [рекомендованных сценариев llm-d](https://llm-d.ai/docs/well-lit-paths) или топологий инференса, [создайте задачу](https://github.com/agentgateway/benchmarks/issues) с описанием вашего сценария.

**Разделение prefill/decode (P/D) не используется.** Каждая реплика vLLM выполняет и prefill, и decode. [Конфигурация сравнения](https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/suites/llm-d-benchmark/scenarios/defaults/agentgateway-comparison.yaml) отключает отдельные реплики prefill и sidecar маршрутизации P/D, поэтому все варианты используют одинаковую топологию серверов моделей. Результаты сравнивают маршрутизацию внутри этой топологии, а не влияние разделения P/D.

Таблица обобщает опубликованную серию тестов. Сведения о конфигурации см. в [манифесте серии тестов](https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/reports/llm-d-benchmark/optimized-baseline-qwen3-32b-h100/optimized-baseline-v0230-gateway-refresh-20260817/campaign-manifest.yaml), а время выполнения и хеши общей конфигурации — в [данных происхождения серии тестов](https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/reports/llm-d-benchmark/optimized-baseline-qwen3-32b-h100/optimized-baseline-v0230-gateway-refresh-20260817/campaign-provenance.yaml).

| Параметр | Значение |
| --- | --- |
| Провайдер кластера | `gke` (Google Kubernetes Engine) |
| Тип и модель ускорителя | NVIDIA H100 GPU (`gpu`, `h100`) |
| Всего ускорителей | 16 GPU (8 реплик × 2 GPU на реплику) |
| Тип бэкенда | `vllm` |
| Модель | `Qwen/Qwen3-32B` |

> [!NOTE]
> Это опубликованные результаты для agentgateway **v1.4.1**, независимо от выбранной версии документации.

### Нагрузка {#workload}

[Конфигурация нагрузки](https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/suites/llm-d-benchmark/workloads/upstream-optimized-baseline.yaml.in) использует потоковые запросы генерации со следующими настройками:

- **Поступление запросов:** случайное (пуассоновское).
- **Тайм-аут запроса:** 300 секунд.
- **Группы с общим префиксом:** 150 групп по пять промптов.
- **Длина промптов:** 6,000 токенов для общего системного промпта и 1,200 токенов для пользовательского.
- **Целевая длина вывода:** 1,000 токенов.
- **Многоходовый диалог:** отключён.
- **Заданная частота:** 3–60 запросов/с на измеряемых этапах после прогрева.
