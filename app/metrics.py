from prometheus_client import Counter, Histogram

total_requests = Counter("total_requests", "Total HTTP requests", ["path", "method"])
success_count = Counter("success_count", "Successful requests", ["path", "method"])
failure_count = Counter("failure_count", "Failed requests", ["path", "method"])
request_latency_ms = Histogram("request_latency_ms", "Request latency (ms)", ["path", "method"])
