# 🎓 Mission Debrief: Silent Scaling Failure

## What Happened
Quota violations don't always cause obvious errors. The Deployment shows `DESIRED: 5 CURRENT: 2` but without checking events, the root cause isn't obvious.

## Kubernetes Events — Your Debugging Best Friend

```bash
# All events in namespace, newest first:
kubectl get events -n k8squest --sort-by='.lastTimestamp'

# Filter by reason:
kubectl get events -n k8squest --field-selector reason=FailedCreate

# Watch events in real-time:
kubectl get events -n k8squest -w

# Events for a specific object:
kubectl describe deployment scaled-app -n k8squest | grep -A20 Events
```

## Common Event Reasons

| Reason | Meaning |
|--------|---------|
| `FailedCreate` | ReplicaSet failed to create pod (quota, admission, etc.) |
| `BackOff` | Container crashing repeatedly |
| `Pulled` | Image pulled successfully |
| `Failed` | Image pull failed |
| `OOMKilling` | OOM killer fired |
| `Evicted` | Pod evicted (disk/memory pressure) |

## Event Retention

Events are only kept for 1 hour by default. For production debugging, stream events to a logging system (Elasticsearch, CloudWatch, etc.).

## Real-World Monitoring

Production clusters should alert on:
- `FailedCreate` events (quota, policy violations)
- High restart counts
- OOMKilling events
- Node pressure events

## Commands

```bash
kubectl get events -n k8squest --sort-by='.lastTimestamp'
kubectl describe replicaset -n k8squest -l app=scaled-app | tail -20
kubectl describe resourcequota pod-quota -n k8squest
```
