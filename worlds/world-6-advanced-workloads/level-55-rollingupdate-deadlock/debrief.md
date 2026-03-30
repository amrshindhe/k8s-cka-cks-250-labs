# 🎓 Mission Debrief: Deployment Rollout Deadlocked

## What Happened
Setting both `maxSurge: 0` and `maxUnavailable: 0` creates a logical impossibility:
- Can't bring a new pod up first (maxSurge: 0)
- Can't take an old pod down first (maxUnavailable: 0)
- Result: complete deadlock

## Rolling Update Mechanics

```
replicas: 3, maxSurge: 1, maxUnavailable: 0

Step 1: [v1][v1][v1]         → Create 1 extra (v2)
Step 2: [v1][v1][v1][v2]     → v2 becomes Ready
Step 3: [v1][v1][v2]         → Terminate 1 v1
Step 4: [v1][v1][v2][v2]     → Create another v2
Step 5: [v1][v2][v2]         → Terminate 1 v1
Step 6: [v1][v2][v2][v2]     → Create last v2
Step 7: [v2][v2][v2]         → Terminate last v1 ✅
```

## Strategy Comparison

| maxSurge | maxUnavailable | Behavior |
|----------|---------------|---------|
| 1 | 0 | Zero-downtime (1 extra pod) |
| 0 | 1 | Minimal resources (1 pod down at a time) |
| 25% | 25% | Balanced (default) |
| 0 | 0 | ❌ DEADLOCK — never do this |
| 100% | 100% | Recreate all (causes downtime) |

## Real-World Incident

An engineer read that `maxUnavailable: 0` meant zero downtime and assumed adding `maxSurge: 0` would "save resources." The combination deadlocked the rollout. They noticed 20 minutes later when their CI/CD pipeline timed out on `kubectl rollout status`.

## Interview Questions

**Q: "How do you achieve zero-downtime rolling updates?"**
**A:** Set `maxUnavailable: 0` and `maxSurge: 1` (or higher). This ensures old pods aren't removed until new pods are healthy. Also requires readiness probes to be configured correctly.

**Q: "What does a percentage mean in maxSurge?"**
**A:** Percentage of desired replicas. With 10 replicas and `maxSurge: 25%`, up to 2 extra pods can exist during rollout (rounded up).

## Commands

```bash
# Watch rollout progress
kubectl rollout status deploy/web-app -n k8squest

# Check rollout history
kubectl rollout history deploy/web-app -n k8squest

# Undo a bad rollout
kubectl rollout undo deploy/web-app -n k8squest
```
