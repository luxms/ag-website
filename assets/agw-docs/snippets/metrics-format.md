Конечная точка `/metrics` прокси возвращает метрики в одном из двух форматов в зависимости от заголовка `Accept`, отправленного сборщиком. Сборщик определяет способ разбора метрик по заголовку ответа `Content-Type`, поэтому он должен соответствовать формату.

### Текстовый формат OpenMetrics {#openmetrics-text-format}

По умолчанию конечная точка возвращает метрики в текстовом формате [OpenMetrics](https://openmetrics.io/). Ответ OpenMetrics заканчивается строкой `# EOF`. Имена образцов счётчиков в ответе заканчиваются на `_total`, а соответствующие строки `# TYPE` — нет.

Прокси задаёт `Content-Type: application/openmetrics-text`, поэтому сборщики разбирают ответ как OpenMetrics без дополнительной настройки. Для запросов браузера, принимающих `text/html`, возвращается `Content-Type: text/plain`, чтобы браузер отображал метрики.

Prometheus, приёмник Prometheus в OpenTelemetry Collector и Grafana Alloy по умолчанию запрашивают OpenMetrics и не требуют изменений. Сборщики, которые не умеют разбирать OpenMetrics, например источник `prometheus_scrape` в Vector, не поддерживаются.

### Формат Prometheus protobuf {#prometheus-protobuf-format}

Если сборщик запрашивает protobuf, например Prometheus с включёнными нативными гистограммами, конечная точка возвращает метрики в формате Prometheus protobuf. Прокси задаёт заголовок `Content-Type: application/vnd.google.protobuf`, поэтому дополнительная настройка сборщика не требуется.
