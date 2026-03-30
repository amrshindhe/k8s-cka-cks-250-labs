## Level 224: Canary Deployment

Kubernetes-native canary using replica ratios:
- 9 stable + 1 canary = 10% canary
- 5 stable + 5 canary = 50% canary

Service selects both by common label (app: api). kube-proxy distributes randomly.

Limitations: only percentage-based, no per-user routing. For advanced canary (header-based, geo): use Argo Rollouts, Flagger, or Istio traffic management.