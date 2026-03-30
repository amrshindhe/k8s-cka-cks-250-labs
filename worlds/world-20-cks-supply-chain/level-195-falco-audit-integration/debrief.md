## Level 195: Falco + Kubernetes Audit Integration

Falco can process two data sources:
1. **Syscalls**: via kernel module/eBPF (runtime behavior)
2. **K8s Audit Logs**: via webhook (API server activity)

For full coverage, configure both. Audit log integration catches:
- kubectl exec into pods
- Secret access
- RBAC changes
- Pod creation anomalies