# 🎓 Mission Debrief: App Slow Due to CPU Throttling

## What Happened
When a container's CPU usage exceeds its `limits.cpu`, the Linux CFS scheduler throttles it — forcing the process to wait before getting CPU time again. This appears as slow response times, not crashes.

## CPU Units

```
1 CPU = 1 vCPU = 1000m (millicores)
500m = 0.5 CPU
100m = 0.1 CPU
  5m = 0.005 CPU  ← absurdly small
```

## CPU vs Memory Limits

| Resource | Exceeds Limit | Effect |
|----------|--------------|--------|
| CPU | Over limit | **Throttled** (slows down, not killed) |
| Memory | Over limit | **OOMKilled** (process terminated) |

CPU throttling is insidious — the pod stays Running and appears healthy, but is extremely slow.

## Detecting CPU Throttling

```bash
# Check with metrics-server:
kubectl top pod -n k8squest

# Check throttle metrics (in node cAdvisor):
# container_cpu_cfs_throttled_seconds_total
# container_cpu_cfs_periods_total
# Throttle % = throttled_seconds / total_periods × 100
```

## Right-Sizing CPU

- **No requests/limits:** Pod gets "Best Effort" QoS — can be evicted under pressure
- **Only requests:** No throttling, but no guarantee of burst
- **requests < limits:** "Burstable" — can burst to limit
- **requests == limits:** "Guaranteed" — never throttled, never evicted under pressure

## Commands

```bash
kubectl top pod -n k8squest
kubectl get pod -n k8squest -l app=throttled-app -o yaml | grep -A8 resources
```
