# 🎓 Mission Debrief: Readiness Probe Wrong Port

## What Happened
Pods show `Running` (container started) but `0/1` in READY column (readiness probe failing). A pod not Ready is removed from Service endpoints — no traffic is sent to it.

## Pod Lifecycle + Traffic

```
Container Running → startupProbe passes → readinessProbe passes → Added to Service endpoints
                                        → readinessProbe fails → Removed from endpoints (no traffic)
                    → livenessProbe fails → Container killed and restarted
```

## Checking Readiness

```bash
kubectl get pods -n k8squest
# NAME          READY   STATUS    RESTARTS
# ready-app-x   0/1     Running   0   ← Running but NOT ready
# ready-app-y   1/1     Running   0   ← Running AND ready

kubectl get endpoints ready-service -n k8squest
# Only Ready pods appear here
```

## When Readiness Probe Fails

- Pod stays in Running state (not killed)
- Pod is removed from Service endpoints
- Traffic stops going to that pod
- Pod is re-added when probe passes again

This is useful for:
- Draining connections during shutdown (`preStop` hook + sleep)
- Temporarily overloaded pods
- Configuration reload

## Interview Questions

**Q: "Pod is Running but getting no traffic. How do you debug?"**
**A:** 1) Check READY column: `kubectl get pods`. 2) If 0/1, check readiness probe: `kubectl describe pod`. 3) Check endpoints: `kubectl get endpoints <service>`. 4) Fix probe configuration.

## Commands

```bash
kubectl get pods -n k8squest -l app=ready-app
kubectl get endpoints -n k8squest
kubectl describe pod -n k8squest -l app=ready-app | grep -A8 Readiness
```
