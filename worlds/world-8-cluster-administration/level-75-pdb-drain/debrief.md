# 🎓 Mission Debrief: PDB Blocks Node Drain

## What Happened
A PodDisruptionBudget with `minAvailable` equal to the replica count creates a mathematical impossibility: you can never disrupt any pod without violating the budget.

## PDB Math

```
replicas: 2, minAvailable: 2
disruptionsAllowed = replicas - minAvailable = 2 - 2 = 0
Result: NO disruptions possible → node drain hangs forever
```

```
replicas: 2, minAvailable: 1
disruptionsAllowed = 2 - 1 = 1
Result: 1 pod can be disrupted → drain proceeds
```

## minAvailable vs maxUnavailable

```yaml
# Keep at least 80% available:
spec:
  minAvailable: "80%"

# Allow up to 20% unavailable:
spec:
  maxUnavailable: "20%"

# Keep at least 2 pods:
spec:
  minAvailable: 2
```

## Node Drain Flow

```
kubectl drain <node>
  → For each pod: Try to evict
  → Check PDB: disruptionsAllowed > 0?
    → Yes: Evict pod, decrement disruptionsAllowed
    → No: Block, keep retrying
```

## Real-World Scenario

DevOps team scheduled maintenance at 2am. Node drain hung for 45 minutes until they force-deleted pods (risky). Root cause: PDB set by a developer who wanted "always all replicas running" without understanding drain implications.

## Interview Questions

**Q: "How do you perform zero-downtime node maintenance?"**
**A:** 1) `kubectl cordon <node>` (stop new pods), 2) `kubectl drain <node> --ignore-daemonsets` (evict existing pods respecting PDB), 3) Perform maintenance, 4) `kubectl uncordon <node>`.

## Commands

```bash
kubectl get pdb -n k8squest
kubectl describe pdb critical-app-pdb -n k8squest
# Simulate drain (dry-run):
kubectl drain <node> --dry-run --ignore-daemonsets
```
