# 🎓 Mission Debrief: ResourceQuota Blocking Pod Creation

## What Happened
ResourceQuota enforces hard limits on total resource consumption in a namespace. When a new pod would exceed the quota, it's rejected with an error like: `exceeded quota: compute-quota, requested: requests.cpu=150m, used: requests.cpu=200m, limited: requests.cpu=200m`.

## ResourceQuota Fields

```yaml
spec:
  hard:
    # Compute resources
    requests.cpu: "4"
    requests.memory: "8Gi"
    limits.cpu: "8"
    limits.memory: "16Gi"

    # Object counts
    pods: "20"
    services: "10"
    persistentvolumeclaims: "5"
    secrets: "20"
    configmaps: "20"
```

## Checking Quota Usage

```bash
kubectl describe resourcequota -n k8squest
# Output:
# Name:            compute-quota
# Namespace:       k8squest
# Resource         Used   Hard
# --------         ----   ----
# limits.cpu       300m   400m    ← close to limit
# requests.cpu     150m   200m    ← close to limit
```

## Real-World Incident

A team had a namespace quota of `requests.cpu: 4`. During a traffic spike, HPA tried to scale from 5 to 12 pods (each needing 500m CPU = 6 CPU total). The scale-out failed silently — HPA kept trying, pods stayed at quota maximum, site was degraded for 20 minutes before ops noticed.

## Interview Questions

**Q: "How do you find which namespace is consuming the most resources?"**
**A:** `kubectl get resourcequota --all-namespaces` or `kubectl top pods --all-namespaces`.

**Q: "What happens when a pod creation is blocked by quota?"**
**A:** The ReplicaSet controller records an event: `Error creating: pods "x" is forbidden: exceeded quota`. The pod is never created. Check events with `kubectl get events -n <ns>`.

## Commands

```bash
kubectl describe resourcequota -n k8squest
kubectl get events -n k8squest --sort-by='.lastTimestamp'
kubectl top pods -n k8squest
```
