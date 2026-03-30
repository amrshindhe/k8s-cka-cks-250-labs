## Level 221: Namespace-Based Multi-Tenancy

Kubernetes namespace isolation:
- **Separate namespaces**: Prevents naming conflicts
- **ResourceQuota**: Limits resource usage per team
- **LimitRange**: Default/max limits for pods
- **RBAC**: Each team admin in their namespace only
- **NetworkPolicy**: Isolate team traffic
- **PSA labels**: Security standards per team

For stronger isolation (untrusted tenants): use separate clusters or virtual cluster tools.