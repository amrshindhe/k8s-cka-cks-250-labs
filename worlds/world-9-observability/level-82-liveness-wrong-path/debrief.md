# 🎓 Mission Debrief: Liveness Probe Wrong HTTP Path

## What Happened
HTTP liveness probes succeed on 2xx/3xx responses and fail on 4xx/5xx or connection refused. `/healthz-does-not-exist` returns 404 → probe fails 3 times → pod killed → CrashLoopBackOff.

## HTTP Probe Success Criteria

```
2xx (200-299): ✅ Healthy
3xx (300-399): ✅ Healthy (redirect = alive)
4xx (400-499): ❌ Unhealthy
5xx (500-599): ❌ Unhealthy
Timeout:       ❌ Unhealthy
Connection refused: ❌ Unhealthy
```

## Probe Types Comparison

```yaml
# HTTP check (most common for web apps):
livenessProbe:
  httpGet:
    path: /healthz
    port: 8080
    httpHeaders:
    - name: Accept
      value: application/json

# TCP check (for non-HTTP services):
livenessProbe:
  tcpSocket:
    port: 5432

# Command check (most flexible):
livenessProbe:
  exec:
    command:
    - cat
    - /tmp/healthy
```

## Standard Health Endpoint Best Practices

```
GET /healthz  → liveness (is the process alive?)
GET /readyz   → readiness (can I handle traffic?)
GET /metrics  → prometheus metrics
```

## Real-World Incident

A team deployed a Java app with a custom health endpoint at `/actuator/health`. Someone copy-pasted a Go template that used `/healthz`. The probe kept failing, pods kept restarting, eventually the whole deployment was stuck in CrashLoopBackOff during a critical demo.

## Commands

```bash
kubectl get pods -n k8squest -l app=health-app  # Check RESTARTS column
kubectl describe pod -n k8squest -l app=health-app | grep -A10 Liveness
kubectl exec -n k8squest <pod> -- wget -qO- localhost/healthz-does-not-exist
```
