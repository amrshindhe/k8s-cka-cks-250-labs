# 🎓 Mission Debrief: Job Fails Immediately

## What Happened
Two bugs combined: a missing command script AND backoffLimit of 0 meant the job had no chance to succeed or retry.

## Job Failure Behavior

```
backoffLimit: 0  → 1 attempt, then permanent failure
backoffLimit: 3  → up to 4 total attempts (1 initial + 3 retries)
backoffLimit: 6  → default value
```

## restartPolicy in Jobs

| Policy | Behavior |
|--------|---------|
| `Never` | Failed pod stays for log inspection; new pod created for retry |
| `OnFailure` | Same container restarted in same pod |

For Jobs, use `Never` when you need to inspect failed pod logs. Use `OnFailure` for simpler retry logic.

## Real-World Incident

A DB migration job was set with `backoffLimit: 0` as a "safety measure" (the team didn't want the migration to run twice). The first attempt failed due to a network blip. The migration never ran. App deployed with missing DB schema. Production errors for 2 hours.

**Lesson:** Use idempotent migrations and allow retries. A well-written migration should be safe to run multiple times.

## Interview Questions

**Q: "How do you make a Kubernetes Job safe to retry?"**
**A:** Write idempotent tasks (safe to run multiple times), set `backoffLimit: 3-6`, use `restartPolicy: Never` to preserve failed pod logs.

**Q: "How do you view logs from a failed Job pod?"**
**A:** `kubectl get pods -n <ns> --selector=job-name=<jobname>` to find pods, then `kubectl logs <pod> -n <ns>` or `kubectl logs <pod> -n <ns> --previous`.

## Commands

```bash
kubectl get job migration-job -n k8squest
kubectl describe job migration-job -n k8squest
kubectl get pods -n k8squest --selector=job-name=migration-job
kubectl logs -n k8squest <pod-name>
```
