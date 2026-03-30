# 🎓 Mission Debrief: Pod Requesting Non-Existent Scheduler

## What Happened
Each pod is assigned to a scheduler by name. The default scheduler is `default-scheduler`. If you specify a `schedulerName` that no running scheduler watches for, the pod is simply ignored — it stays in Pending with no events.

## Custom Schedulers

Kubernetes supports multiple schedulers running simultaneously. Each scheduler watches for pods with a specific `schedulerName`:

```yaml
# Pod for custom scheduler:
spec:
  schedulerName: gpu-scheduler

# The custom scheduler deployment watches for this name
```

## When You Need Custom Schedulers

- GPU workloads requiring special placement logic
- Batch systems with bin-packing optimization
- Topology-aware placement beyond built-in support
- Priority-aware placement for financial workloads

## Scheduler Profiles (k8s 1.18+)

Multiple scheduling profiles in ONE scheduler:
```yaml
# kube-scheduler config
profiles:
- schedulerName: default-scheduler
  plugins: ...
- schedulerName: high-throughput-scheduler
  plugins: ...
```

## Debugging Pending Pods

```
kubectl describe pod <name> → Events section
No events → no scheduler picked it up (wrong schedulerName)
"Insufficient cpu" → resource constraints
"node(s) didn't match node selector" → nodeSelector/affinity issue
"0/3 nodes are available" → could be anything above
```

## Commands

```bash
kubectl get pod custom-scheduled-pod -n k8squest -o yaml | grep scheduler
kubectl describe pod custom-scheduled-pod -n k8squest | grep -A5 Events
```
