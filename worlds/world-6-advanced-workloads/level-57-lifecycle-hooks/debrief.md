# 🎓 Mission Debrief: PostStart Hook Crashing Pod

## What Happened
Kubernetes lifecycle hooks are executed at specific container lifecycle events. When a `postStart` hook fails (non-zero exit), Kubernetes immediately kills the container. This appears as the pod cycling through `ContainerCreating` → `Error` → `CrashLoopBackOff`.

## Lifecycle Hook Timing

```
Container starts
      ↓
PostStart hook runs (ASYNC with container's main process)
      ↓  ← if hook fails → container killed
Container reaches Running state
      ↓
[... container runs ...]
      ↓
SIGTERM signal sent to container
PreStop hook runs (SYNC — blocks until complete)
      ↓
Container gets SIGTERM again
      ↓
After terminationGracePeriodSeconds → SIGKILL
```

## Hook Types

**exec** — Runs a command inside the container:
```yaml
lifecycle:
  postStart:
    exec:
      command: ["/bin/sh", "-c", "echo started > /tmp/started"]
```

**httpGet** — Makes an HTTP GET request:
```yaml
lifecycle:
  postStart:
    httpGet:
      path: /healthz
      port: 8080
```

## Common postStart Use Cases
- Register with service discovery (Consul, etc.)
- Warm up connection pools
- Write PID file
- Send startup notification

## Common preStop Use Cases
- Deregister from service discovery
- Drain active connections (`sleep 5`)
- Flush caches to disk
- Send shutdown notification

## Real-World Incident

A team's microservice had a postStart hook that called their service discovery API to register itself. During a deployment, the service discovery endpoint was temporarily unavailable. The hook failed, all pods crashed, and the service had a 15-minute outage.

**Fix:** Retry logic in the hook: `until curl -f http://consul/register; do sleep 1; done`

## Interview Questions

**Q: "What's the difference between a postStart hook and a readiness probe?"**
**A:** postStart runs once immediately after container starts. Readiness probes run continuously to determine if the container should receive traffic. A failed postStart kills the container; a failed readiness probe just removes it from the service endpoints.

## Commands

```bash
kubectl describe pod -n k8squest -l app=hook-demo
kubectl get events -n k8squest --field-selector reason=BackOff
```
