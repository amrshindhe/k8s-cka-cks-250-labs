# 🎓 Mission Debrief: Find Root Cause in Previous Logs

## What Happened
When a container crashes, Kubernetes keeps the previous container's logs available via `--previous` flag. This is crucial for post-mortem debugging.

## Log Access Patterns

```bash
# Current running container:
kubectl logs <pod> -n <ns>

# Previous crashed instance:
kubectl logs <pod> -n <ns> --previous

# Specific container in multi-container pod:
kubectl logs <pod> -n <ns> -c <container-name>

# Stream (follow) live logs:
kubectl logs <pod> -n <ns> -f

# Last N lines:
kubectl logs <pod> -n <ns> --tail=50

# From a specific time:
kubectl logs <pod> -n <ns> --since=1h
kubectl logs <pod> -n <ns> --since-time=2024-01-01T00:00:00Z
```

## Deployment Logs (All Pods)

```bash
# Logs from all pods matching label
kubectl logs -n k8squest -l app=my-app --all-containers

# Logs from all pods in deployment (needs selector)
kubectl logs -n k8squest deployment/my-app
```

## Log Persistence
Pod logs are lost when pod is deleted (unless aggregated to external system like Elasticsearch). `--previous` only works while the pod still exists with a terminated container instance.

## Interview Questions

**Q: "How do you debug an app that crashed during initialization?"**
**A:** `kubectl logs <pod> --previous` to see crashed container output. If container died before writing logs: check exit code in `kubectl describe pod`, use `kubectl debug` to attach a debug container.

## Commands

```bash
kubectl logs -n k8squest -l app=env-crash-app --previous
kubectl describe pod -n k8squest -l app=env-crash-app | grep -A5 Environment
```
