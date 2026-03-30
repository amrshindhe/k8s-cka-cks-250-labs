## Level 227: Resource Right-Sizing

Over-provisioned resources:
- Waste cluster capacity
- Prevent efficient bin-packing
- Increase costs (cloud)

Tools:
- `kubectl top pod`: Current usage
- VPA (Vertical Pod Autoscaler): Suggests recommendations
- Goldilocks (Fairwinds): VPA recommendations in dashboard
- Prometheus + Grafana: Historical usage

Right-size requests to p95 actual usage. Set limits 2-3x requests for bursting.