## Level 129: Cross-Namespace NetworkPolicy

When using only `podSelector` in a NetworkPolicy `from` rule, it matches pods in the **same namespace**. For cross-namespace access, combine `namespaceSelector` + `podSelector`:
```yaml
from:
- namespaceSelector:
    matchLabels:
      kubernetes.io/metadata.name: monitoring
  podSelector:
    matchLabels:
      app: prometheus
```
Note: Both selectors in one element = AND condition. Separate elements = OR condition.