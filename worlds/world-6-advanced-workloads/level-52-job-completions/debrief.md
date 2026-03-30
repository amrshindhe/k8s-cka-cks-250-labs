# 🎓 Mission Debrief: Batch Job Won't Finish

## What Happened
Your Job had `parallelism: 0` — an invalid configuration that prevents any pods from being created. A Job with 0 parallelism will sit forever with no active pods and no progress.

## How Kubernetes Jobs Work

```
completions: 5    → Run until 5 pods succeed
parallelism: 2    → Run up to 2 pods simultaneously

Timeline:
  t=0  → Pod-1 starts, Pod-2 starts
  t=2  → Pod-1 completes ✅, Pod-3 starts
  t=2  → Pod-2 completes ✅, Pod-4 starts
  t=4  → Pod-3 ✅, Pod-4 ✅ → Pod-5 starts
  t=6  → Pod-5 ✅ → Job complete! (5/5)
```

## Key Job Fields

| Field | Meaning |
|-------|---------|
| `completions` | How many pods must succeed total |
| `parallelism` | Max pods running simultaneously |
| `backoffLimit` | Max retries on failure |
| `activeDeadlineSeconds` | Overall job timeout |

## Common Job Patterns

**Single run (default):**
```yaml
completions: 1
parallelism: 1
```

**Batch processing:**
```yaml
completions: 100
parallelism: 10  # 10 at a time, 100 total
```

**Work queue (completions omitted):**
```yaml
parallelism: 3   # Run 3 workers until all succeed
```

## Real-World Incident

A data pipeline team set `parallelism: 0` while trying to "pause" a job during a maintenance window. They forgot to restore it before going home. The nightly batch job showed as "running" in their dashboard (it existed) but processed zero records overnight.

**Impact:** 12 hours of missing data in their analytics warehouse.

**Fix:** `kubectl patch job data-processor -n prod -p '{"spec":{"parallelism":5}}'`

## Interview Questions

**Q: "How do you run a one-time task in Kubernetes?"**
**A:** Use a Job with `completions: 1, parallelism: 1`. Set `restartPolicy: Never` or `OnFailure`.

**Q: "What's the difference between a Job and a CronJob?"**
**A:** A Job runs once (or N completions). A CronJob creates Jobs on a schedule (like crontab).

## Commands You Mastered

```bash
# Watch job progress
kubectl get job data-processor -n k8squest -w

# See job pods
kubectl get pods -n k8squest --selector=job-name=data-processor

# Check logs of a completed pod
kubectl logs -n k8squest <pod-name>
```
