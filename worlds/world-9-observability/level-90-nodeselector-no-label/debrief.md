# 🎓 Mission Debrief: Pod Pending — NodeSelector Label Missing

## What Happened
nodeSelector requires an exact label match on the node. If no node has the required label, the pod waits indefinitely in Pending state.

## Debugging Pending Pods — Systematic Approach

```
1. kubectl get pods -n <ns>           → See which pods are Pending
2. kubectl describe pod <pod> -n <ns> → Events: tells you WHY
3. Read the event message:
   "0/3 nodes are available: 3 node(s) didn't match Pod's node affinity/selector"
   → Check nodeSelector / affinity

   "0/3 nodes are available: Insufficient cpu"
   → Check resource requests vs node capacity

   "0/3 nodes are available: node(s) had taint {key:val}, that the pod didn't tolerate"
   → Check tolerations
```

## nodeSelector vs Affinity Trade-offs

| Feature | nodeSelector | nodeAffinity |
|---------|-------------|-------------|
| Operators | Only = | In, NotIn, Exists, Gt, Lt |
| Soft preference | No | Yes (preferred) |
| Logic | AND only | AND + OR |
| Readability | Simple | Verbose |

## Labeling Strategy

For real SSD vs HDD scenarios:
```bash
# Label nodes based on actual hardware
kubectl label node worker-1 disktype=ssd
kubectl label node worker-2 disktype=hdd
kubectl label node worker-3 disktype=ssd
```

## Interview Questions

**Q: "A pod is in Pending. Walk me through your debugging process."**
**A:** `kubectl describe pod` → Events section → check for: nodeSelector/affinity mismatch, resource exhaustion, taints/tolerations, PVC not found, image pull issues.

## Commands

```bash
kubectl get nodes --show-labels | grep disktype
kubectl label node <node-name> disktype=ssd
kubectl describe pod ssd-pod -n k8squest | grep -A10 Events
```
