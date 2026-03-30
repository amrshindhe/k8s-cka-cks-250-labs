# 🎓 Mission Debrief: Pod Rejected by LimitRange

## What Happened
LimitRange policies are applied by an admission controller when pods are created. If a container's resources fall outside the allowed range, the pod is immediately rejected.

## LimitRange Fields

```yaml
spec:
  limits:
  - type: Container   # or Pod, PersistentVolumeClaim
    max:
      cpu: "2"
      memory: "1Gi"    # Container cannot exceed this
    min:
      cpu: "100m"
      memory: "64Mi"   # Container must request at least this
    default:           # Applied when limit is not specified
      cpu: "500m"
      memory: "256Mi"
    defaultRequest:    # Applied when request is not specified
      cpu: "100m"
      memory: "128Mi"
    maxLimitRequestRatio:
      cpu: "4"         # limit cannot be > 4x the request
```

## LimitRange vs ResourceQuota

| Feature | LimitRange | ResourceQuota |
|---------|-----------|---------------|
| Scope | Per container/pod | Entire namespace |
| Enforces | Min/max per resource | Total namespace usage |
| Sets defaults | Yes | No |

## Interview Questions

**Q: "Why would you set a LimitRange in a namespace?"**
**A:** To prevent single pods from consuming all cluster resources, to ensure all pods have resource limits (required for HPA), and to set reasonable defaults so developers don't need to specify resources every time.

## Commands

```bash
kubectl describe limitrange -n k8squest
kubectl get limitrange -n k8squest -o yaml
```
