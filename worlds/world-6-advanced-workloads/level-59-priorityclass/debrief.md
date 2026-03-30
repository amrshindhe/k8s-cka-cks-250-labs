# 🎓 Mission Debrief: Pod Uses Non-Existent PriorityClass

## What Happened
A pod referenced a PriorityClass by name that didn't exist. This causes an immediate scheduling error. PriorityClass is a cluster-scoped resource that must be created before pods can reference it.

## PriorityClass Explained

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: high-priority
value: 1000           # Higher = more important
globalDefault: false  # If true, assigned to pods without explicit class
preemptionPolicy: PreemptLowerPriority  # default
description: "Use for critical production workloads"
```

## Priority Values Guide

| Priority Class | Value | Use Case |
|---------------|-------|---------|
| system-cluster-critical | 2000000000 | K8s system components |
| system-node-critical | 2000001000 | Node-level critical |
| high-priority | 1000 | Production critical workloads |
| default | 0 | Normal workloads |
| low-priority | -100 | Batch/background jobs |

## Preemption
If cluster resources are full and a high-priority pod needs to schedule, Kubernetes will **evict lower-priority pods** to make room. This is "preemption."

## Real-World Use Cases
- Database pods — high priority (never preempt)
- Batch processing — low priority (OK to preempt)
- Production API — high priority
- Dev/staging — low priority

## Interview Questions

**Q: "How does Kubernetes decide which pod to schedule when resources are limited?"**
**A:** By PriorityClass value (higher wins). If a higher-priority pod can't schedule, it may preempt (evict) lower-priority pods.

**Q: "What happens to a preempted pod?"**
**A:** It's terminated gracefully (SIGTERM + terminationGracePeriod) and returns to Pending, waiting to be scheduled elsewhere.

## Commands

```bash
kubectl get priorityclass
kubectl describe priorityclass high-priority
kubectl get pod critical-worker -n k8squest -o yaml | grep priorityClass
```
