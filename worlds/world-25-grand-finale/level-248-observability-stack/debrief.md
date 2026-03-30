## Level 248: Observability Stack

The three pillars of observability:
1. **Metrics**: Prometheus (time-series) + Grafana (visualization)
2. **Logs**: Loki/Elasticsearch + Grafana/Kibana
3. **Traces**: Jaeger/Zipkin + Grafana Tempo

kube-prometheus-stack includes:
- Prometheus Operator (manages Prometheus via CRDs)
- Pre-built Kubernetes dashboards
- Default alert rules (node/pod/PVC alerts)
- Alertmanager (PagerDuty, Slack integrations)