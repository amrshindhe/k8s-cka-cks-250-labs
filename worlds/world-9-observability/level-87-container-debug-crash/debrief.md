# 🎓 Mission Debrief: Debug Crashing Container

## What Happened
`CrashLoopBackOff` is one of the most common Kubernetes issues. The container starts, crashes, Kubernetes restarts it with increasing delays (exponential backoff: 10s, 20s, 40s, 80s, 160s, 300s).

## Debugging CrashLoopBackOff

```bash
# Step 1: Check pod status
kubectl get pods -n k8squest

# Step 2: Check current logs
kubectl logs crash-pod -n k8squest

# Step 3: Check PREVIOUS logs (before restart)
kubectl logs crash-pod -n k8squest --previous

# Step 4: Describe for events
kubectl describe pod crash-pod -n k8squest

# Step 5: Check exit code
kubectl get pod crash-pod -n k8squest -o yaml | grep -A5 lastState
```

## Exit Code Reference

| Exit Code | Meaning |
|-----------|---------|
| 0 | Success |
| 1 | General error |
| 2 | Misuse of shell command |
| 126 | Command found but not executable |
| 127 | Command not found |
| 137 | OOMKilled (SIGKILL) |
| 143 | Graceful termination (SIGTERM) |

## kubectl debug (Kubernetes 1.23+)

When the container is too broken to exec into:
```bash
# Add debug container to running pod
kubectl debug -it crash-pod -n k8squest   --image=busybox   --target=app   --copy-to=debug-pod

# Debug copy of pod with different image
kubectl debug crash-pod -n k8squest   --copy-to=debug-copy   --set-image=app=busybox   -it -- sh
```

## Interview Questions

**Q: "How do you get logs from a crashed container?"**
**A:** `kubectl logs <pod> --previous` shows the logs from the last terminated container instance.

**Q: "A pod is in CrashLoopBackOff but `kubectl logs` shows nothing. Why?"**
**A:** The container crashes before writing any logs, OR the container writes to stderr and you need to check exit code in `kubectl describe pod`.

## Commands

```bash
kubectl logs crash-pod -n k8squest --previous
kubectl describe pod crash-pod -n k8squest
kubectl debug -it crash-pod -n k8squest --image=busybox:1.36
```
