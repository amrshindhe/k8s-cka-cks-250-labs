## Level 160: Namespace Network Isolation

By default, all pods can communicate across all namespaces. In multi-tenant environments, create a default-deny NetworkPolicy in each namespace:
```yaml
spec:
  podSelector: {}  # Matches all pods
  policyTypes: [Ingress, Egress]  # Deny all
```
Then explicitly allow required traffic. This implements zero-trust networking.