# 🎓 Mission Debrief: Slow App Killed Before Ready

## What Happened
Without a `startupProbe`, the `livenessProbe` starts checking immediately after `initialDelaySeconds`. For slow-starting apps (JVM warmup, database migration, etc.), the liveness probe times out before the app is ready and kills the container → CrashLoopBackOff.

## Three Probe Types

```
Container starts
    │
    ├── startupProbe: Is app started? (fires repeatedly until success or timeout)
    │        ↓ succeeds
    ├── readinessProbe: Is app ready for traffic? (continuous, affects Service endpoints)
    └── livenessProbe: Is app alive? (continuous, kills if fails)
```

## startupProbe Configuration

```yaml
startupProbe:
  httpGet:
    path: /healthz
    port: 8080
  failureThreshold: 30   # Max 30 failures
  periodSeconds: 10      # Check every 10s
  # Total allowed startup time = 30 × 10 = 300 seconds
```

While startupProbe is failing: liveness and readiness probes are **disabled**.
Once startupProbe succeeds: it **stops** running, liveness/readiness take over.

## Real-World Scenario

Spring Boot application with database migration on startup. Normal startup: 45s. Under load: up to 90s. Without startupProbe, liveness probe (initialDelay: 30s, failureThreshold: 3, period: 10s = max 60s) killed it during migration. Added startupProbe with 15×20s = 300s budget.

## Interview Questions

**Q: "What's the difference between startupProbe and initialDelaySeconds?"**
**A:** initialDelaySeconds delays the first probe check but the timeout is fixed. startupProbe is flexible — it keeps retrying until `failureThreshold × periodSeconds` elapses, giving slow apps a dynamic window.

**Q: "When would readiness fail but liveness succeed?"**
**A:** App is running but temporarily overloaded (too many requests). It should stop receiving traffic (readiness fails) but shouldn't be killed (liveness succeeds).

## Commands

```bash
kubectl describe pod -n k8squest -l app=slow-app | grep -E "Restart|Liveness|Startup"
kubectl get pod -n k8squest -l app=slow-app -o wide
```
