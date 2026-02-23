User Metadata Service — SLO Document

Service Description
User Metadata Service provides APIs to create and retrieve user metadata.

Service Level Objectives

Availability
Target: 99.9% monthly uptime

Latency
Target: p95 latency < 200ms

Error Rate
Target: < 0.1% failed requests

Service Level Indicators

• Successful requests / total requests
• p95 latency from Prometheus histogram
• Failure count from metrics

Error Budget

99.9% availability allows 0.1% downtime.
Monthly error budget = ~43 minutes downtime.

Alerting Strategy

Fast Burn Alert
If error rate > 5% for 5 minutes.

Slow Burn Alert
If error rate > 1% for 1 hour.

Latency Alert
If p99 latency > 500ms for 10 minutes.

Traffic Anomaly
If request rate drops or spikes unexpectedly.

Monitoring Tools

Metrics: Prometheus
Dashboards: Grafana
Logs: Kubernetes logs with request_id
