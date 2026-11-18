Сравните производительность agentgateway в автономном режиме (standalone) и обычного Kubernetes Service при маршрутизации инференса.

В автономном режиме планировщика запросов agentgateway работает как sidecar-прокси вместе с [Endpoint Picker Extension (EPP)](https://llm-d.ai/docs/architecture/router/epp) и взаимодействует с ним через localhost. В этом тесте автономная конфигурация запущена в Kubernetes без полного стека Gateway API.

Инструкции по настройке см. в [README тестов инференса](https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/README.md).

{{< reuse "agw-docs/pages/agentgateway/benchmarking/environment.md" >}}

## Результаты {#results}

{{< reuse "agw-docs/pages/agentgateway/benchmarking/results-notes.md" >}}

| Метрика | Kubernetes Service | agentgateway в автономном режиме | Изменение относительно базового варианта |
| :--- | :--- | :--- | :--- |
| Пиковое число выходных токенов/с | 6,910 | 16,178 | +134.1% |
| Достигнутое число запросов/с | 6.70 | 16.52 | +146.5% |
| TTFT p50 (с) | 62.9 | 0.1 | −99.8% |
| TTFT p90 (с) | 135.6 | 0.2 | −99.8% |
| ITL p50 (мс) | 30.3 | 52.7 | +73.7% |

### Пропускная способность токенов {#token-throughput}

Графики показывают пропускную способность по входным, выходным и всем токенам в токенах в секунду при исследованных частотах запросов.

{{< benchmark-chart src="img/benchmarks/optimized-baseline-v0230-gateway-refresh-20260817/standalone/throughput_vs_qps.png" alt="Пропускная способность по входным, выходным и всем токенам в зависимости от заданного QPS для agentgateway в автономном режиме и базового Kubernetes Service." >}}

### Средняя задержка {#mean-latency}

Графики показывают средние TTFT, ITL и NTPOT в миллисекундах. Сводная таблица содержит перцентили задержки: TTFT в секундах, ITL в миллисекундах.

{{< benchmark-chart src="img/benchmarks/optimized-baseline-v0230-gateway-refresh-20260817/standalone/latency_vs_qps.png" alt="Средние TTFT, ITL и NTPOT в миллисекундах в зависимости от заданного QPS для agentgateway в автономном режиме и базового Kubernetes Service." >}}

### Время до первого токена (p90) {#time-to-first-token-p90}

График показывает p90 TTFT в миллисекундах, а таблицы — в секундах.

{{< benchmark-chart src="img/benchmarks/optimized-baseline-v0230-gateway-refresh-20260817/standalone/ttft_p90_vs_qps.png" alt="Время до первого токена (p90) в миллисекундах в зависимости от заданного QPS для agentgateway в автономном режиме и базового Kubernetes Service." >}}

{{< reuse "agw-docs/pages/agentgateway/benchmarking/latency-caveat.md" >}}

{{< details title="Данные для каждой частоты запросов" >}}

Пропускная способность вывода указана в токенах/с (больше — лучше), TTFT — в секундах (меньше — лучше).

| Запросов/с | Вывод Kubernetes Service | Вывод agentgateway в автономном режиме | Kubernetes Service TTFT p50 | agentgateway в автономном режиме TTFT p50 | Kubernetes Service TTFT p90 | agentgateway в автономном режиме TTFT p90 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 1,570 | 1,694 | 0.5 | 0.1 | 0.5 | 0.1 |
| 10 | 5,113 | 4,723 | 0.5 | 0.1 | 1.0 | 0.2 |
| 15 | 4,634 | 6,480 | 0.6 | 0.1 | 1.8 | 0.2 |
| 20 | 6,182 | 10,974 | 2.5 | 0.2 | 36.0 | 0.3 |
| 22 | 6,255 | 11,831 | 3.9 | 0.1 | 36.8 | 0.1 |
| 25 | 6,044 | 12,227 | 6.7 | 0.1 | 41.2 | 0.1 |
| 30 | 6,296 | 12,923 | 7.0 | 0.1 | 42.6 | 0.1 |
| 35 | 6,145 | 13,032 | 7.6 | 0.1 | 45.2 | 0.1 |
| 40 | 6,910 | 15,964 | 78.0 | 0.1 | 124.5 | 0.2 |
| 43 | 6,858 | 15,781 | 80.2 | 0.1 | 129.2 | 0.2 |
| 46 | 6,800 | 15,566 | 65.3 | 0.2 | 132.0 | 0.2 |
| 49 | 6,780 | 15,834 | 55.1 | 0.1 | 131.3 | 0.2 |
| 52 | 6,893 | 16,031 | 72.0 | 0.1 | 133.6 | 0.2 |
| 55 | 6,865 | 15,766 | 56.4 | 0.1 | 133.6 | 0.2 |
| 57 | 6,840 | 15,829 | 55.2 | 0.1 | 134.3 | 0.2 |
| 60 | 6,879 | 16,178 | 62.9 | 0.1 | 135.6 | 0.2 |

{{< /details >}}

## Интерпретация ITL {#interpreting-itl}

При 60 запросах/с у agentgateway выше p50 ITL (52.7 мс против 30.3 мс у Kubernetes Service), но также выше пропускная способность и меньше время до первого токена. Оценивайте этот компромисс, рассматривая ITL вместе с TTFT и пропускной способностью.

{{< reuse "agw-docs/pages/agentgateway/benchmarking/methodology.md" >}}

## Источники данных и воспроизведение {#evidence-and-reproduction}

[Опубликованный отчёт](https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/reports/llm-d-benchmark/optimized-baseline-qwen3-32b-h100/optimized-baseline-v0230-gateway-refresh-20260817/service-vs-agentgateway-standalone/README.md), графики и таблицы на этой странице получены в серии тестов `optimized-baseline-v0230-gateway-refresh-20260817`.

- [Нормализованные метрики (CSV)](https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/reports/llm-d-benchmark/optimized-baseline-qwen3-32b-h100/optimized-baseline-v0230-gateway-refresh-20260817/service-vs-agentgateway-standalone/metrics.csv)
- [Манифест серии тестов](https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/reports/llm-d-benchmark/optimized-baseline-qwen3-32b-h100/optimized-baseline-v0230-gateway-refresh-20260817/campaign-manifest.yaml)
- [Происхождение данных серии тестов](https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/reports/llm-d-benchmark/optimized-baseline-qwen3-32b-h100/optimized-baseline-v0230-gateway-refresh-20260817/campaign-provenance.yaml)
- [Средство запуска тестов и инструкции по воспроизведению](https://github.com/agentgateway/benchmarks/blob/522fc04a595faad40e6cb070d0f2275e1314f1f9/inference/README.md)

Для воспроизведения этих результатов используйте версии и конфигурацию из манифеста серии тестов.
