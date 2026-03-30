# 🎓 Mission Debrief: Toleration Effect Mismatch

## What Happened
Three taint effects have different behaviors:

| Effect | New pods? | Existing pods? |
|--------|-----------|---------------|
| NoSchedule | ❌ Blocked | ✅ Stay running |
| PreferNoSchedule | Avoid if possible | ✅ Stay running |
| NoExecute | ❌ Blocked | ❌ **Evicted** unless tolerated |

Your pod tolerated `NoSchedule` so it was scheduled. But `NoExecute` taint evicted it after scheduling.

## Toleration Matching Rules

A toleration matches a taint if:
1. Keys match (or toleration key is empty = matches all)
2. Effects match (or toleration effect is empty = matches all effects)
3. If operator=Equal: values must match
4. If operator=Exists: value field ignored

## Tolerate All Taints (Emergency)

```yaml
tolerations:
- operator: "Exists"  # Matches any key/value/effect
```

Use only for debugging — too permissive for production.

## toleration with tolerationSeconds

```yaml
tolerations:
- key: "node.kubernetes.io/not-ready"
  operator: "Exists"
  effect: "NoExecute"
  tolerationSeconds: 300  # Stay for 5 min, then evict
```

Kubernetes adds this automatically for `not-ready` and `unreachable` nodes.

## Commands

```bash
kubectl describe node <node> | grep -A5 Taints
kubectl describe pod tolerant-pod -n k8squest | grep -A10 Tolerations
kubectl taint node <node> dedicated=gpu:NoExecute  # Add taint (for testing)
kubectl taint node <node> dedicated=gpu:NoExecute- # Remove taint
```
