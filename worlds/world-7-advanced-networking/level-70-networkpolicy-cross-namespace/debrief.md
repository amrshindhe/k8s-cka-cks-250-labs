# 🎓 Mission Debrief: Cross-Namespace Traffic Blocked

## What Happened
In NetworkPolicy, `podSelector` under `from` only matches pods in the **same namespace**. Cross-namespace traffic requires `namespaceSelector`.

## NetworkPolicy from Selector Semantics

```yaml
ingress:
- from:
  - podSelector: {}              # Same namespace only (all pods)
  - namespaceSelector:           # Different namespace
      matchLabels:
        name: monitoring

# OR — pods in monitoring namespace with specific labels:
- from:
  - namespaceSelector:
      matchLabels:
        name: monitoring
    podSelector:
      matchLabels:
        app: prometheus
```

## Logical AND vs OR in from

```yaml
# This is OR — pod in same ns, OR any pod in monitoring ns:
from:
- podSelector: {matchLabels: {app: internal}}
- namespaceSelector: {matchLabels: {name: monitoring}}

# This is AND — pod in monitoring ns WITH label app=prometheus:
from:
- namespaceSelector: {matchLabels: {name: monitoring}}
  podSelector: {matchLabels: {app: prometheus}}
```
(Same list item = AND; separate list items = OR)

## Common Cross-Namespace Patterns

**Allow monitoring:**
```yaml
- from:
  - namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: monitoring
```

**Allow ingress controller (nginx):**
```yaml
- from:
  - namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: ingress-nginx
```

## Namespace Labels

Kubernetes automatically adds `kubernetes.io/metadata.name: <ns-name>` to all namespaces (since 1.21). Use this for reliable namespace selection.

## Interview Questions

**Q: "How do you allow Prometheus to scrape all pods cluster-wide?"**
**A:** In each namespace, create a NetworkPolicy allowing ingress from the monitoring namespace: `namespaceSelector: {matchLabels: {kubernetes.io/metadata.name: monitoring}}`.

**Q: "What's the difference between a single from entry with both selectors vs separate entries?"**
**A:** Same entry = AND logic (pod must match both). Separate entries = OR logic (pod matches either selector).

## Commands

```bash
kubectl get networkpolicy -n k8squest
kubectl label namespace monitoring kubernetes.io/metadata.name=monitoring
kubectl describe networkpolicy allow-internal -n k8squest
```
