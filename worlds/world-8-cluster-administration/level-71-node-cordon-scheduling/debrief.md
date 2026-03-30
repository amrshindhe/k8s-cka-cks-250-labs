# 🎓 Mission Debrief: Pod Stuck Due to Bad NodeSelector

## What Happened
`nodeSelector` is a hard constraint — if no node matches, the pod stays Pending indefinitely.

## nodeSelector vs nodeAffinity

```yaml
# Simple (hard constraint):
nodeSelector:
  disktype: ssd

# Flexible (required):
affinity:
  nodeAffinity:
    requiredDuringSchedulingIgnoredDuringExecution:
      nodeSelectorTerms:
      - matchExpressions:
        - key: disktype
          operator: In
          values: [ssd]

# Flexible (preferred, won't block):
affinity:
  nodeAffinity:
    preferredDuringSchedulingIgnoredDuringExecution:
    - weight: 1
      preference:
        matchExpressions:
        - key: disktype
          operator: In
          values: [ssd]
```

## Labeling Nodes

```bash
# Add label to node
kubectl label node <node-name> disktype=ssd

# Remove label
kubectl label node <node-name> disktype-

# Verify
kubectl get nodes --show-labels
kubectl get nodes -l disktype=ssd
```

## Interview Questions

**Q: "A pod is Pending with 'no nodes available to schedule pods'. How do you diagnose?"**
**A:** 1) `kubectl describe pod` → Events section. 2) Check nodeSelector/affinity. 3) Check taints with `kubectl describe node`. 4) Check resource availability with `kubectl describe node | grep -A5 Allocated`.

## Commands

```bash
kubectl get nodes --show-labels
kubectl describe pod -n k8squest -l app=web-app | grep -A10 Events
kubectl label node <node> disktype=ssd  # If you want to add the label instead
```
