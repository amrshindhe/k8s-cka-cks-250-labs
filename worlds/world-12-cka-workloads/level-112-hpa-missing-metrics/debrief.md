## Level 112: HPA Requires Metrics Server

HPA uses the Metrics API (`metrics.k8s.io`) to read CPU/memory. This API is served by metrics-server. Without it, HPA shows `<unknown>` and cannot scale. In production, metrics-server or Prometheus Adapter provides these metrics. For the CKA exam, know that HPA depends on metrics-server.