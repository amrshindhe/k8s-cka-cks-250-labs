# 🎓 Mission Debrief: HPA Reports Unknown Metrics

## What Happened
The Horizontal Pod Autoscaler calculates CPU utilization as a percentage of the CPU **request**:

```
CPU Utilization % = (current CPU usage) / (CPU request) × 100
```

Without a CPU request, the denominator is undefined → result is `<unknown>`.

## HPA Mechanics

```
metrics-server collects CPU/memory from kubelet
        ↓
HPA controller queries metrics-server
        ↓
HPA calculates: currentUtil = avgCPU / cpuRequest
        ↓
If currentUtil > target → scale UP
If currentUtil < target → scale DOWN
```

## Resource Requests vs Limits

| Field | Purpose | HPA uses? |
|-------|---------|-----------|
| `requests.cpu` | Scheduling, baseline for HPA% | ✅ Yes |
| `limits.cpu` | Maximum CPU throttling | ❌ No |
| `requests.memory` | Scheduling | ✅ Yes (for memory HPA) |
| `limits.memory` | OOM kill threshold | ❌ No |

## Real-World Incident

An e-commerce team deployed an HPA thinking it would auto-scale during a sale event. During the sale, CPU spiked but HPA showed `<unknown>` and didn't scale. Site went down. Post-mortem revealed: no resource requests set.

**Cost:** $200K in lost revenue.

**Lesson:** Always set resource requests. Use VPA (Vertical Pod Autoscaler) to right-size them.

## Interview Questions

**Q: "Why must resource requests be set for HPA to work?"**
**A:** HPA expresses target as a percentage of requests. Without requests, Kubernetes can't calculate what percentage of capacity is being used.

**Q: "What's the difference between HPA and VPA?"**
**A:** HPA changes the number of pod replicas. VPA changes the resource requests/limits on existing pods.

## Commands

```bash
kubectl get hpa -n k8squest
kubectl describe hpa scalable-app-hpa -n k8squest
kubectl top pods -n k8squest  # requires metrics-server
```
