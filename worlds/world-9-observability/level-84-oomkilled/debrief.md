# 🎓 Mission Debrief: Container OOMKilled

## What Happened
When a container's memory usage exceeds its `limits.memory`, the Linux kernel's OOM Killer terminates the process. Kubernetes records this as `OOMKilled`.

## Diagnosing OOMKilled

```bash
kubectl describe pod <pod> -n k8squest
# Look for:
# Last State:     Terminated
#   Reason:       OOMKilled
#   Exit Code:    137   ← 137 = SIGKILL (128 + 9)

# Or:
kubectl get pod <pod> -n k8squest -o yaml | grep -A5 lastState
```

## Memory Limit vs Request

```
requests.memory → Used for scheduling (guaranteed)
limits.memory   → Hard ceiling (OOMKill if exceeded)

If limits > requests:
  App gets burstable QoS class
  Can use up to limits, but may be evicted under pressure

If limits == requests:
  Guaranteed QoS class
  Never evicted under pressure
```

## How to Right-Size Memory

1. Run without limits first: `kubectl top pod`
2. Add 20-50% headroom above observed peak
3. Monitor for OOMKills in production: `kubectl get events | grep OOM`

## Real-World Incident

A Redis pod was given `limits.memory: 256Mi` but the dataset grew to 300Mi. OOMKill at 2am during low traffic. Redis restarted cleanly (it's designed for this), but the 30-second restart caused cache misses that cascaded to the database.

**Fix:** `limits.memory: 512Mi` + Redis maxmemory policy `allkeys-lru`.

## Interview Questions

**Q: "What exit code indicates OOMKilled?"**
**A:** Exit code 137 (SIGKILL = signal 9, 128+9=137).

**Q: "How do you prevent OOMKills in production?"**
**A:** Right-size with `kubectl top`, add alerts on memory usage >80%, use VPA for automatic right-sizing, implement memory limits with appropriate headroom.

## Commands

```bash
kubectl top pod -n k8squest
kubectl get events -n k8squest | grep OOM
kubectl describe pod -n k8squest -l app=memory-app | grep -A5 "Last State"
```
