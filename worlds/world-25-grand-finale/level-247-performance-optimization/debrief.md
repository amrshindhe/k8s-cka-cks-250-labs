## Level 247: Resource Optimization

Optimization workflow:
1. Measure: `kubectl top pods` + Prometheus historical data
2. Analyze: p50/p95/p99 CPU and memory usage
3. Right-size requests to p95 usage
4. Set limits 2-3x requests
5. Add HPA for variable workloads
6. Consider Cluster Autoscaler for node-level efficiency
7. Use VPA for automatic right-sizing

Rule of thumb: requests at average usage, limits at burst capacity.