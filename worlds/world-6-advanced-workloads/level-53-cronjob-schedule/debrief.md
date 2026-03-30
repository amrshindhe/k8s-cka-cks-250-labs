# 🎓 Mission Debrief: CronJob Schedule Syntax Error

## What Happened
Kubernetes CronJob uses the standard Unix cron format with **exactly 5 fields**. Some systems (like Spring Scheduler) use 6 fields with a seconds field. Kubernetes does not support the seconds field.

## Cron Field Reference

```
┌──── minute (0-59)
│  ┌─── hour (0-23)
│  │  ┌── day-of-month (1-31)
│  │  │  ┌─ month (1-12)
│  │  │  │  ┌ day-of-week (0-6, Sun=0)
│  │  │  │  │
*  *  *  *  *
```

## Common Cron Expressions

| Schedule | Meaning |
|----------|---------|
| `0 * * * *` | Every hour at :00 |
| `*/5 * * * *` | Every 5 minutes |
| `0 2 * * *` | Every day at 2am |
| `0 0 * * 0` | Every Sunday midnight |
| `0 9 * * 1-5` | Weekdays at 9am |
| `@hourly` | Shorthand for hourly |

## Real-World Incident

A developer copy-pasted a Spring Boot cron expression `0 */30 * * * *` (6-field with seconds) into a Kubernetes CronJob. The CronJob was created without error (K8s validates lazily), but the schedule was invalid and the job never ran. Their nightly report wasn't generated for a week before anyone noticed.

## Interview Questions

**Q: "How do you create a job that runs every day at midnight?"**
**A:** `schedule: "0 0 * * *"` or `@daily`

**Q: "What happens if a CronJob's previous run is still running when the next trigger fires?"**
**A:** It depends on `concurrencyPolicy`: `Allow` (default) starts another, `Forbid` skips, `Replace` kills the old one.

## Commands You Mastered

```bash
# Check CronJob schedule and last run
kubectl get cronjob -n k8squest

# See jobs created by the CronJob
kubectl get jobs -n k8squest

# Manually trigger a CronJob now
kubectl create job manual-run --from=cronjob/cleanup-job -n k8squest
```
