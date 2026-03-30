#!/usr/bin/env python3
"""Generate K8sQuest levels 51-100 (Worlds 6-10)"""
import os, stat
from pathlib import Path

BASE = Path("/Users/test/Desktop/kubernetes-all-notes/k8squest-additional/k8squest/worlds")

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)

def make_exec(path):
    path.chmod(path.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)

def level(world, slug, name, desc, obj, xp, diff, time_, concepts,
          broken, solution, validate, h1, h2, h3, debrief):
    d = BASE / world / slug
    write(d/"mission.yaml", f"name: \"{name}\"\ndescription: \"{desc}\"\nobjective: \"{obj}\"\nxp: {xp}\ndifficulty: {diff}\nexpected_time: {time_}\nconcepts:\n" + "".join(f"  - {c}\n" for c in concepts))
    write(d/"broken.yaml", broken)
    write(d/"solution.yaml", solution)
    v = d/"validate.sh"
    write(v, validate)
    make_exec(v)
    write(d/"hint-1.txt", h1)
    write(d/"hint-2.txt", h2)
    write(d/"hint-3.txt", h3)
    write(d/"debrief.md", debrief)
    print(f"  ✅ {slug}")

print("=== World 6: Advanced Workloads ===")
W6 = "world-6-advanced-workloads"

level(W6, "level-51-daemonset-tolerations",
"DaemonSet Tainted Out",
"DaemonSet pods won't schedule on control-plane node due to missing toleration",
"Add toleration so DaemonSet runs on ALL nodes including control-plane",
200, "intermediate", "15m",
["DaemonSet","tolerations","taints","control-plane"],
"""\
---
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: log-collector
  namespace: k8squest
spec:
  selector:
    matchLabels:
      app: log-collector
  template:
    metadata:
      labels:
        app: log-collector
    spec:
      # ❌ Missing toleration for control-plane node taint
      containers:
      - name: log-collector
        image: busybox:1.36
        command: ["sh","-c","while true; do echo logging; sleep 10; done"]
        resources:
          requests:
            cpu: "10m"
            memory: "16Mi"
""",
"""\
---
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: log-collector
  namespace: k8squest
spec:
  selector:
    matchLabels:
      app: log-collector
  template:
    metadata:
      labels:
        app: log-collector
    spec:
      # ✅ Tolerate control-plane taint so pod runs on ALL nodes
      tolerations:
      - key: node-role.kubernetes.io/control-plane
        operator: Exists
        effect: NoSchedule
      containers:
      - name: log-collector
        image: busybox:1.36
        command: ["sh","-c","while true; do echo logging; sleep 10; done"]
        resources:
          requests:
            cpu: "10m"
            memory: "16Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking DaemonSet tolerations..."
DESIRED=$(kubectl get ds log-collector -n k8squest -o jsonpath='{.status.desiredNumberScheduled}' 2>/dev/null)
READY=$(kubectl get ds log-collector -n k8squest -o jsonpath='{.status.numberReady}' 2>/dev/null)
if [[ -z "$DESIRED" ]]; then echo "❌ DaemonSet not found"; exit 1; fi
if [[ "$DESIRED" -gt 0 && "$READY" == "$DESIRED" ]]; then
  echo "✅ DaemonSet running on all $READY nodes!"
  exit 0
else
  echo "❌ DaemonSet desired=$DESIRED ready=$READY"
  kubectl get pods -n k8squest -l app=log-collector -o wide
  exit 1
fi
""",
"Your log collector DaemonSet isn't running on every node. Some nodes are being excluded.",
"Run `kubectl get pods -n k8squest -l app=log-collector -o wide` to see which nodes are missing pods. Then check `kubectl describe node <control-plane-node>` to see if it has any taints.",
"The control-plane node has a taint `node-role.kubernetes.io/control-plane:NoSchedule`. Add a toleration to the DaemonSet spec:\n```yaml\ntolerationsations:\n- key: node-role.kubernetes.io/control-plane\n  operator: Exists\n  effect: NoSchedule\n```",
"""\
# 🎓 Mission Debrief: DaemonSet Tainted Out

## What Happened
Your log-collector DaemonSet was deployed but couldn't run on the control-plane node. The control-plane node carries a taint `node-role.kubernetes.io/control-plane:NoSchedule` that repels pods by default — protecting the node for Kubernetes system components.

## How Kubernetes Handles Taints & Tolerations

```
Node Taint:     node-role.kubernetes.io/control-plane:NoSchedule
                        ↓
                 "I repel all pods..."
                        ↓
         ...unless they have a matching toleration
```

Taints have three effects:
- **NoSchedule** — Don't place new pods here
- **PreferNoSchedule** — Try not to place pods here
- **NoExecute** — Evict existing pods and don't schedule new ones

## Why DaemonSets Need This

DaemonSets are designed to run one pod per node (e.g., log collectors, monitoring agents, CNI plugins). However, control-plane nodes are tainted by default. If your DaemonSet needs to run everywhere — including control-plane — you must explicitly tolerate the taint.

### Common DaemonSets that need this toleration:
- Log collectors (Fluentd, Filebeat)
- Node metrics exporters (Node Exporter)
- Security agents (Falco)
- CNI plugins (Calico, Cilium)

## The Fix

```yaml
tolerations:
- key: node-role.kubernetes.io/control-plane
  operator: Exists
  effect: NoSchedule
# Also for older clusters:
- key: node-role.kubernetes.io/master
  operator: Exists
  effect: NoSchedule
```

## Real-World Incident Example

### Scenario: Missing Security Agent at TechCorp
A security team deployed Falco (runtime threat detection) as a DaemonSet. In production their cluster had 3 worker nodes and 1 control-plane node. Falco was missing from the control-plane node.

**Impact:** An attacker who gained access to the control-plane node wasn't detected by Falco for 4 hours.

**Root cause:** Missing toleration for control-plane taint.

**Fix:** Added toleration, Falco began running on all 4 nodes.

**Lesson:** Always check DaemonSet pod count matches your total node count.

## Interview Questions

**Q: "When would you use a DaemonSet over a Deployment?"**
**A:** DaemonSets ensure exactly one pod per node, useful for node-level concerns: log collection, monitoring agents, network plugins, storage daemons. Deployments manage a desired replica count spread across nodes.

**Q: "How do you check if a DaemonSet is running everywhere?"**
**A:** `kubectl get ds <name> -n <ns>` — compare DESIRED vs READY. `kubectl get pods -o wide` shows which nodes each pod landed on.

**Q: "What's the difference between NoSchedule and NoExecute taints?"**
**A:** NoSchedule prevents new pods from being scheduled. NoExecute additionally evicts any existing pods that don't tolerate the taint.

## Commands You Mastered

```bash
# Check DaemonSet status
kubectl get ds log-collector -n k8squest

# See which nodes pods are on
kubectl get pods -n k8squest -l app=log-collector -o wide

# Check node taints
kubectl describe node <node-name> | grep -A5 Taints

# Add toleration by editing
kubectl edit ds log-collector -n k8squest
```

## Next Steps
You now understand how DaemonSets interact with node taints. Next challenge: Job parallelism and completion tracking.
""")

level(W6, "level-52-job-completions",
"Batch Job Won't Finish",
"Kubernetes Job configured with parallelism: 0 which is invalid",
"Fix Job configuration so it completes all 5 tasks successfully",
200, "intermediate", "10m",
["Job","parallelism","completions","batch"],
"""\
---
apiVersion: batch/v1
kind: Job
metadata:
  name: data-processor
  namespace: k8squest
spec:
  completions: 5
  parallelism: 0   # ❌ Invalid! parallelism must be >= 1
  backoffLimit: 3
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: worker
        image: busybox:1.36
        command: ["sh","-c","echo Processing task; sleep 2; echo Done"]
        resources:
          requests:
            cpu: "10m"
            memory: "16Mi"
""",
"""\
---
apiVersion: batch/v1
kind: Job
metadata:
  name: data-processor
  namespace: k8squest
spec:
  completions: 5
  parallelism: 2   # ✅ Run 2 pods at a time until 5 completions reached
  backoffLimit: 3
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: worker
        image: busybox:1.36
        command: ["sh","-c","echo Processing task; sleep 2; echo Done"]
        resources:
          requests:
            cpu: "10m"
            memory: "16Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking Job status..."
SUCCEEDED=$(kubectl get job data-processor -n k8squest -o jsonpath='{.status.succeeded}' 2>/dev/null)
PARALLELISM=$(kubectl get job data-processor -n k8squest -o jsonpath='{.spec.parallelism}' 2>/dev/null)
if [[ -z "$SUCCEEDED" ]]; then echo "❌ Job not found"; exit 1; fi
if [[ "$PARALLELISM" -ge 1 && "$SUCCEEDED" -ge 5 ]]; then
  echo "✅ Job completed! $SUCCEEDED/5 tasks done, parallelism=$PARALLELISM"
  exit 0
else
  echo "❌ Job status: succeeded=$SUCCEEDED parallelism=$PARALLELISM"
  kubectl get job data-processor -n k8squest
  exit 1
fi
""",
"The batch job isn't making any progress. Something about its configuration prevents it from ever running.",
"Run `kubectl describe job data-processor -n k8squest` and look at the spec. What does `parallelism: 0` mean for how many pods get created?",
"The `parallelism: 0` field means zero pods are created at any time — the job can never make progress. Change it to at least `parallelism: 1` (or `2` to run faster). The job needs to create `completions: 5` total successful pods.",
"""\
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
""")

level(W6, "level-53-cronjob-schedule",
"CronJob Schedule Syntax Error",
"CronJob has 6-field cron expression but Kubernetes only accepts 5 fields",
"Fix the cron schedule to use valid 5-field syntax",
150, "beginner", "8m",
["CronJob","cron","schedule","syntax"],
"""\
---
apiVersion: batch/v1
kind: CronJob
metadata:
  name: cleanup-job
  namespace: k8squest
spec:
  schedule: "*/5 * * * * *"   # ❌ 6 fields! Kubernetes cron needs exactly 5
  jobTemplate:
    spec:
      template:
        spec:
          restartPolicy: OnFailure
          containers:
          - name: cleanup
            image: busybox:1.36
            command: ["sh","-c","echo Cleaning up old data"]
            resources:
              requests:
                cpu: "10m"
                memory: "16Mi"
""",
"""\
---
apiVersion: batch/v1
kind: CronJob
metadata:
  name: cleanup-job
  namespace: k8squest
spec:
  schedule: "*/5 * * * *"   # ✅ 5 fields: minute hour day month weekday
  jobTemplate:
    spec:
      template:
        spec:
          restartPolicy: OnFailure
          containers:
          - name: cleanup
            image: busybox:1.36
            command: ["sh","-c","echo Cleaning up old data"]
            resources:
              requests:
                cpu: "10m"
                memory: "16Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking CronJob schedule..."
SCHEDULE=$(kubectl get cronjob cleanup-job -n k8squest -o jsonpath='{.spec.schedule}' 2>/dev/null)
if [[ -z "$SCHEDULE" ]]; then echo "❌ CronJob not found"; exit 1; fi
FIELDS=$(echo "$SCHEDULE" | wc -w)
if [[ "$FIELDS" -eq 5 ]]; then
  echo "✅ CronJob has valid 5-field schedule: $SCHEDULE"
  exit 0
else
  echo "❌ CronJob schedule has $FIELDS fields (need 5): $SCHEDULE"
  exit 1
fi
""",
"Your cleanup CronJob was created but there's something wrong with its schedule syntax. It won't run at the expected times.",
"Run `kubectl get cronjob cleanup-job -n k8squest` and look at the SCHEDULE column. Then count the space-separated fields in the schedule string.",
"Kubernetes cron uses exactly 5 fields: `minute hour day-of-month month day-of-week`. Your schedule `*/5 * * * * *` has 6 fields — one too many. Remove the last `*` to get `*/5 * * * *` (every 5 minutes).",
"""\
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
""")

level(W6, "level-54-job-backofflimit",
"Job Fails Immediately — No Retries",
"Job has backoffLimit: 0 so first failure permanently marks it as failed",
"Fix backoffLimit to allow retries AND fix the underlying container command",
200, "intermediate", "12m",
["Job","backoffLimit","restartPolicy","debugging"],
"""\
---
apiVersion: batch/v1
kind: Job
metadata:
  name: migration-job
  namespace: k8squest
spec:
  backoffLimit: 0   # ❌ Zero retries — first failure = permanent failure
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: migrator
        image: busybox:1.36
        command: ["sh","-c","run-migration.sh"]   # ❌ Script doesn't exist
        resources:
          requests:
            cpu: "10m"
            memory: "16Mi"
""",
"""\
---
apiVersion: batch/v1
kind: Job
metadata:
  name: migration-job
  namespace: k8squest
spec:
  backoffLimit: 3   # ✅ Allow 3 retries
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: migrator
        image: busybox:1.36
        command: ["sh","-c","echo Running migration; sleep 2; echo Migration complete"]  # ✅ Valid command
        resources:
          requests:
            cpu: "10m"
            memory: "16Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking migration job..."
SUCCEEDED=$(kubectl get job migration-job -n k8squest -o jsonpath='{.status.succeeded}' 2>/dev/null)
BACKOFF=$(kubectl get job migration-job -n k8squest -o jsonpath='{.spec.backoffLimit}' 2>/dev/null)
if [[ -z "$SUCCEEDED" ]]; then echo "❌ Job not found"; exit 1; fi
if [[ "$BACKOFF" -ge 1 && "$SUCCEEDED" -ge 1 ]]; then
  echo "✅ Migration completed! backoffLimit=$BACKOFF succeeded=$SUCCEEDED"
  exit 0
else
  echo "❌ job succeeded=$SUCCEEDED backoffLimit=$BACKOFF"
  kubectl describe job migration-job -n k8squest | tail -20
  exit 1
fi
""",
"Your database migration job immediately shows as Failed with no retry attempts.",
"Run `kubectl describe job migration-job -n k8squest` and look at both the `Back Off Limit` field and the pod events. What command is the container trying to run?",
"Two problems: (1) `backoffLimit: 0` means zero retries — the first failure permanently kills the job. Set it to `3`. (2) The command `run-migration.sh` doesn't exist in the busybox image. Replace with a valid command like `sh -c 'echo Running migration'`.",
"""\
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
""")

level(W6, "level-55-rollingupdate-deadlock",
"Deployment Rollout Deadlocked",
"maxSurge: 0 and maxUnavailable: 0 simultaneously prevents any rolling update progress",
"Fix the rolling update strategy so deployment can update without deadlock",
250, "intermediate", "15m",
["Deployment","rollingUpdate","maxSurge","maxUnavailable","strategy"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-app
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 0        # ❌ Can't add new pods
      maxUnavailable: 0  # ❌ Can't remove old pods
                         # Result: complete deadlock, nothing can change!
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web
        image: nginx:1.24
        ports:
        - containerPort: 80
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-app
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1        # ✅ Allow 1 extra pod during update
      maxUnavailable: 0  # ✅ Keep all pods available (zero-downtime)
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web
        image: nginx:1.25
        ports:
        - containerPort: 80
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking rolling update strategy..."
SURGE=$(kubectl get deploy web-app -n k8squest -o jsonpath='{.spec.strategy.rollingUpdate.maxSurge}' 2>/dev/null)
UNAVAIL=$(kubectl get deploy web-app -n k8squest -o jsonpath='{.spec.strategy.rollingUpdate.maxUnavailable}' 2>/dev/null)
READY=$(kubectl get deploy web-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ -z "$SURGE" ]]; then echo "❌ Deployment not found"; exit 1; fi
if [[ "$SURGE" != "0" || "$UNAVAIL" != "0" ]] && [[ "$READY" -ge 3 ]]; then
  echo "✅ Rolling update strategy is valid: maxSurge=$SURGE maxUnavailable=$UNAVAIL, ready=$READY"
  exit 0
else
  echo "❌ Strategy deadlocked: maxSurge=$SURGE maxUnavailable=$UNAVAIL (both cannot be 0)"
  exit 1
fi
""",
"You updated the deployment image but the rollout appears completely stuck with no pods being replaced.",
"Run `kubectl rollout status deploy/web-app -n k8squest`. Then check the strategy: `kubectl get deploy web-app -n k8squest -o yaml | grep -A5 rollingUpdate`. What happens when both maxSurge and maxUnavailable are 0?",
"With `maxSurge: 0` Kubernetes can't create new pods before removing old ones. With `maxUnavailable: 0` it can't remove old pods either. Both zero = total deadlock. Fix: set `maxSurge: 1` (allow one extra pod). This enables zero-downtime rolling updates.",
"""\
# 🎓 Mission Debrief: Deployment Rollout Deadlocked

## What Happened
Setting both `maxSurge: 0` and `maxUnavailable: 0` creates a logical impossibility:
- Can't bring a new pod up first (maxSurge: 0)
- Can't take an old pod down first (maxUnavailable: 0)
- Result: complete deadlock

## Rolling Update Mechanics

```
replicas: 3, maxSurge: 1, maxUnavailable: 0

Step 1: [v1][v1][v1]         → Create 1 extra (v2)
Step 2: [v1][v1][v1][v2]     → v2 becomes Ready
Step 3: [v1][v1][v2]         → Terminate 1 v1
Step 4: [v1][v1][v2][v2]     → Create another v2
Step 5: [v1][v2][v2]         → Terminate 1 v1
Step 6: [v1][v2][v2][v2]     → Create last v2
Step 7: [v2][v2][v2]         → Terminate last v1 ✅
```

## Strategy Comparison

| maxSurge | maxUnavailable | Behavior |
|----------|---------------|---------|
| 1 | 0 | Zero-downtime (1 extra pod) |
| 0 | 1 | Minimal resources (1 pod down at a time) |
| 25% | 25% | Balanced (default) |
| 0 | 0 | ❌ DEADLOCK — never do this |
| 100% | 100% | Recreate all (causes downtime) |

## Real-World Incident

An engineer read that `maxUnavailable: 0` meant zero downtime and assumed adding `maxSurge: 0` would "save resources." The combination deadlocked the rollout. They noticed 20 minutes later when their CI/CD pipeline timed out on `kubectl rollout status`.

## Interview Questions

**Q: "How do you achieve zero-downtime rolling updates?"**
**A:** Set `maxUnavailable: 0` and `maxSurge: 1` (or higher). This ensures old pods aren't removed until new pods are healthy. Also requires readiness probes to be configured correctly.

**Q: "What does a percentage mean in maxSurge?"**
**A:** Percentage of desired replicas. With 10 replicas and `maxSurge: 25%`, up to 2 extra pods can exist during rollout (rounded up).

## Commands

```bash
# Watch rollout progress
kubectl rollout status deploy/web-app -n k8squest

# Check rollout history
kubectl rollout history deploy/web-app -n k8squest

# Undo a bad rollout
kubectl rollout undo deploy/web-app -n k8squest
```
""")

level(W6, "level-56-init-container-volume",
"Init Container Volume Not Shared",
"Init container writes to /tmp but main container reads from /data — no shared volume",
"Add shared emptyDir volume and fix mount paths so init container data reaches main container",
250, "intermediate", "15m",
["initContainers","emptyDir","volumes","volumeMounts"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-with-init
  namespace: k8squest
spec:
  initContainers:
  - name: config-generator
    image: busybox:1.36
    command: ["sh","-c","echo 'server_port=8080' > /tmp/config.properties"]
    # ❌ Writes to /tmp but no volume defined — data is lost after init container exits
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh","-c","cat /data/config.properties && sleep 3600"]
    # ❌ Reads from /data but no volume mounted here either
    resources:
      requests:
        cpu: "10m"
        memory: "16Mi"
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-with-init
  namespace: k8squest
spec:
  # ✅ Shared emptyDir volume between init and main containers
  volumes:
  - name: shared-config
    emptyDir: {}
  initContainers:
  - name: config-generator
    image: busybox:1.36
    command: ["sh","-c","echo 'server_port=8080' > /data/config.properties"]
    volumeMounts:
    - name: shared-config   # ✅ Mount shared volume
      mountPath: /data
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh","-c","cat /data/config.properties && sleep 3600"]
    volumeMounts:
    - name: shared-config   # ✅ Same shared volume
      mountPath: /data
    resources:
      requests:
        cpu: "10m"
        memory: "16Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking pod init container volume sharing..."
PHASE=$(kubectl get pod app-with-init -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [[ -z "$PHASE" ]]; then echo "❌ Pod not found"; exit 1; fi
VOLS=$(kubectl get pod app-with-init -n k8squest -o jsonpath='{.spec.volumes}' 2>/dev/null)
if [[ "$PHASE" == "Running" && -n "$VOLS" ]]; then
  echo "✅ Pod is Running with shared volumes configured!"
  exit 0
else
  echo "❌ Pod phase=$PHASE volumes=$VOLS"
  kubectl describe pod app-with-init -n k8squest | tail -20
  exit 1
fi
""",
"Your pod's init container runs but the main container crashes complaining it can't find a config file.",
"Run `kubectl logs app-with-init -n k8squest -c app` to see the error. Then look at the pod spec: does the init container and main container share any volume? How does data normally flow between init containers and main containers?",
"Init containers and main containers have completely separate filesystems. To share data, you need an `emptyDir` volume mounted in BOTH. Add `volumes: [{name: shared-config, emptyDir: {}}]` in the pod spec, then add `volumeMounts` for that volume in both the init container (write path) and the main container (read path).",
"""\
# 🎓 Mission Debrief: Init Container Volume Not Shared

## What Happened
Each container in a pod has its own isolated filesystem. Writing to `/tmp` inside an init container doesn't make that data visible to the main container. To share data between containers (including init containers), you must explicitly create a shared volume.

## Init Container Use Cases

```
Init containers run SEQUENTIALLY before main containers:

[Init-1: Download config] ──→ [Init-2: Validate config] ──→ [Main App: Read config]
         writes to /shared            reads /shared                 reads /shared
              ↕                            ↕                             ↕
         emptyDir volume            emptyDir volume              emptyDir volume
```

## Volume Types for Inter-Container Sharing

**emptyDir** — Temporary scratch space, lives as long as the pod:
```yaml
volumes:
- name: shared-data
  emptyDir: {}
```

**emptyDir with memory** — Uses RAM instead of disk:
```yaml
volumes:
- name: fast-tmp
  emptyDir:
    medium: Memory
    sizeLimit: 100Mi
```

## Real-World Init Container Patterns

1. **Download configuration from secret manager**
2. **Wait for dependencies** (`until nc -z db 5432; do sleep 1; done`)
3. **Database migration** before app starts
4. **Clone git repo** into shared volume
5. **Render template files** with environment values

## Real-World Incident

A startup's app container kept failing to find its SSL certificates. The init container downloaded certs to `/etc/ssl/certs` but that path wasn't mounted as a shared volume. The certs existed in the init container's ephemeral filesystem, not in the main container. Took 3 hours to debug.

## Interview Questions

**Q: "What's the order of container startup in a pod?"**
**A:** Init containers run first, in order, each must complete successfully before the next starts. Once all init containers finish, all main containers start simultaneously.

**Q: "How do you pass data from an init container to the main container?"**
**A:** Mount a shared `emptyDir` volume in both containers. Init container writes to it, main container reads from it.

## Commands

```bash
# Check init container logs
kubectl logs app-with-init -n k8squest -c config-generator

# Check main container logs
kubectl logs app-with-init -n k8squest -c app

# Inspect volumes
kubectl get pod app-with-init -n k8squest -o yaml | grep -A10 volumes
```
""")

level(W6, "level-57-lifecycle-hooks",
"PostStart Hook Crashing Pod",
"Container lifecycle PostStart hook always exits with error, preventing pod from becoming Ready",
"Fix the PostStart hook command so the container can start successfully",
200, "intermediate", "12m",
["lifecycle","postStart","preStop","hooks"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hook-demo
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: hook-demo
  template:
    metadata:
      labels:
        app: hook-demo
    spec:
      containers:
      - name: app
        image: nginx:1.25
        lifecycle:
          postStart:
            exec:
              command: ["sh","-c","exit 1"]   # ❌ Always fails! Prevents pod reaching Running
          preStop:
            exec:
              command: ["sh","-c","sleep 5"]
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hook-demo
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: hook-demo
  template:
    metadata:
      labels:
        app: hook-demo
    spec:
      containers:
      - name: app
        image: nginx:1.25
        lifecycle:
          postStart:
            exec:
              command: ["sh","-c","echo 'App started successfully'"]  # ✅ Succeeds
          preStop:
            exec:
              command: ["sh","-c","sleep 5"]
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking lifecycle hook..."
READY=$(kubectl get deploy hook-demo -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ -z "$READY" ]]; then echo "❌ Deployment not found"; exit 1; fi
if [[ "$READY" -ge 1 ]]; then
  echo "✅ Deployment has $READY ready pod(s) — PostStart hook succeeded!"
  exit 0
else
  echo "❌ Deployment readyReplicas=$READY"
  kubectl get pods -n k8squest -l app=hook-demo
  exit 1
fi
""",
"Your deployment pods keep failing. They start but never become Ready.",
"Run `kubectl describe pod -n k8squest -l app=hook-demo` and look at the Events section. Look specifically for anything about 'PostStart' or lifecycle hooks.",
"The `postStart.exec.command` is running `exit 1` which always fails. When a PostStart hook fails, Kubernetes kills the container. Change the command to something that succeeds, like `sh -c 'echo started'`.",
"""\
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
""")

level(W6, "level-58-topology-spread",
"Pods Bunching on One Node",
"TopologySpreadConstraint has whenUnsatisfiable: DoNotSchedule with too-strict requirements",
"Fix topology spread constraints so all pods can be scheduled",
300, "advanced", "20m",
["topologySpreadConstraints","scheduling","high-availability"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ha-app
  namespace: k8squest
spec:
  replicas: 4
  selector:
    matchLabels:
      app: ha-app
  template:
    metadata:
      labels:
        app: ha-app
    spec:
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: kubernetes.io/hostname
        whenUnsatisfiable: DoNotSchedule  # ❌ Blocks scheduling if spread impossible
        labelSelector:
          matchLabels:
            app: ha-app
        minDomains: 5   # ❌ Requires 5 nodes but cluster has fewer
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ha-app
  namespace: k8squest
spec:
  replicas: 4
  selector:
    matchLabels:
      app: ha-app
  template:
    metadata:
      labels:
        app: ha-app
    spec:
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: kubernetes.io/hostname
        whenUnsatisfiable: ScheduleAnyway  # ✅ Best-effort spread, doesn't block
        labelSelector:
          matchLabels:
            app: ha-app
        # ✅ Removed minDomains — not requiring specific node count
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking topology spread..."
READY=$(kubectl get deploy ha-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ -z "$READY" ]]; then echo "❌ Deployment not found"; exit 1; fi
if [[ "$READY" -ge 4 ]]; then
  echo "✅ All $READY pods are running!"
  exit 0
else
  echo "❌ Only $READY/4 pods ready"
  kubectl get pods -n k8squest -l app=ha-app -o wide
  exit 1
fi
""",
"Your high-availability app deployment has 4 replicas but some or all pods are stuck in Pending.",
"Run `kubectl get pods -n k8squest -l app=ha-app` to see pod states. For any Pending pod, run `kubectl describe pod <pod-name> -n k8squest` and look at the Events section for scheduling failure reasons.",
"The `whenUnsatisfiable: DoNotSchedule` makes the spread constraint mandatory. Combined with `minDomains: 5`, it requires 5 nodes. Change `whenUnsatisfiable: ScheduleAnyway` (best-effort spread) and remove the `minDomains` field.",
"""\
# 🎓 Mission Debrief: Pods Bunching on One Node

## What Happened
`TopologySpreadConstraints` with `DoNotSchedule` and `minDomains: 5` demanded 5 nodes before scheduling any pods. If you have fewer nodes, ALL pods are blocked.

## TopologySpreadConstraints Explained

```yaml
topologySpreadConstraints:
- maxSkew: 1             # Max difference in pod count between topology domains
  topologyKey: kubernetes.io/hostname   # What's a "topology domain"?
  whenUnsatisfiable: DoNotSchedule  # Hard constraint
  labelSelector:
    matchLabels:
      app: my-app
```

**maxSkew: 1** means the difference between the most-loaded and least-loaded node cannot exceed 1.

## whenUnsatisfiable Values

| Value | Behavior |
|-------|---------|
| `DoNotSchedule` | Hard constraint — pod blocked if constraint can't be met |
| `ScheduleAnyway` | Best-effort — scheduler tries to spread but won't block |

## When to Use Each

- **DoNotSchedule**: Critical HA requirements where uneven spread is unacceptable
- **ScheduleAnyway**: Development, or when spreading is desired but not mandatory

## Practical HA Pattern

```yaml
topologySpreadConstraints:
# Spread across zones (hard)
- maxSkew: 1
  topologyKey: topology.kubernetes.io/zone
  whenUnsatisfiable: DoNotSchedule
  labelSelector: {matchLabels: {app: web}}
# Spread across nodes within zone (soft)
- maxSkew: 2
  topologyKey: kubernetes.io/hostname
  whenUnsatisfiable: ScheduleAnyway
  labelSelector: {matchLabels: {app: web}}
```

## Interview Questions

**Q: "How do you ensure pods are spread across availability zones?"**
**A:** Use `topologySpreadConstraints` with `topologyKey: topology.kubernetes.io/zone`. Nodes must be labeled with their zone.

**Q: "How does this differ from podAntiAffinity?"**
**A:** podAntiAffinity (required) is binary — either all pods spread or none scheduled. TopologySpreadConstraints allows finer control via `maxSkew` and `whenUnsatisfiable`.

## Commands

```bash
# Check node labels
kubectl get nodes --show-labels

# See current pod spread
kubectl get pods -n k8squest -l app=ha-app -o wide

# Debug pending pods
kubectl describe pod <pending-pod> -n k8squest | grep -A10 Events
```
""")

level(W6, "level-59-priorityclass",
"Pod Uses Non-Existent PriorityClass",
"Pod references priorityClassName that hasn't been created yet",
"Create the PriorityClass then redeploy the pod",
200, "intermediate", "12m",
["PriorityClass","scheduling","preemption","priority"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: critical-worker
  namespace: k8squest
spec:
  priorityClassName: "high-priority"   # ❌ PriorityClass doesn't exist
  containers:
  - name: worker
    image: nginx:1.25
    resources:
      requests:
        cpu: "50m"
        memory: "64Mi"
""",
"""\
---
# ✅ Create the PriorityClass first
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: high-priority
value: 1000
globalDefault: false
description: "High priority for critical workloads"
---
# ✅ Now the pod can reference it
apiVersion: v1
kind: Pod
metadata:
  name: critical-worker
  namespace: k8squest
spec:
  priorityClassName: "high-priority"
  containers:
  - name: worker
    image: nginx:1.25
    resources:
      requests:
        cpu: "50m"
        memory: "64Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking PriorityClass and Pod..."
PC=$(kubectl get priorityclass high-priority -o jsonpath='{.value}' 2>/dev/null)
PHASE=$(kubectl get pod critical-worker -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [[ -z "$PC" ]]; then echo "❌ PriorityClass 'high-priority' not found"; exit 1; fi
if [[ "$PHASE" != "Running" ]]; then echo "❌ Pod phase=$PHASE"; exit 1; fi
echo "✅ PriorityClass value=$PC, Pod is Running!"
exit 0
""",
"Your critical worker pod is stuck in Pending with an error about scheduling.",
"Run `kubectl describe pod critical-worker -n k8squest` and look at the Events. What does the error say about `priorityClassName`? Run `kubectl get priorityclass` to see what priority classes exist.",
"The PriorityClass `high-priority` doesn't exist yet. Create it first: `kubectl apply` a `PriorityClass` resource with `value: 1000` and `name: high-priority`. Then recreate or patch the pod.",
"""\
# 🎓 Mission Debrief: Pod Uses Non-Existent PriorityClass

## What Happened
A pod referenced a PriorityClass by name that didn't exist. This causes an immediate scheduling error. PriorityClass is a cluster-scoped resource that must be created before pods can reference it.

## PriorityClass Explained

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: high-priority
value: 1000           # Higher = more important
globalDefault: false  # If true, assigned to pods without explicit class
preemptionPolicy: PreemptLowerPriority  # default
description: "Use for critical production workloads"
```

## Priority Values Guide

| Priority Class | Value | Use Case |
|---------------|-------|---------|
| system-cluster-critical | 2000000000 | K8s system components |
| system-node-critical | 2000001000 | Node-level critical |
| high-priority | 1000 | Production critical workloads |
| default | 0 | Normal workloads |
| low-priority | -100 | Batch/background jobs |

## Preemption
If cluster resources are full and a high-priority pod needs to schedule, Kubernetes will **evict lower-priority pods** to make room. This is "preemption."

## Real-World Use Cases
- Database pods — high priority (never preempt)
- Batch processing — low priority (OK to preempt)
- Production API — high priority
- Dev/staging — low priority

## Interview Questions

**Q: "How does Kubernetes decide which pod to schedule when resources are limited?"**
**A:** By PriorityClass value (higher wins). If a higher-priority pod can't schedule, it may preempt (evict) lower-priority pods.

**Q: "What happens to a preempted pod?"**
**A:** It's terminated gracefully (SIGTERM + terminationGracePeriod) and returns to Pending, waiting to be scheduled elsewhere.

## Commands

```bash
kubectl get priorityclass
kubectl describe priorityclass high-priority
kubectl get pod critical-worker -n k8squest -o yaml | grep priorityClass
```
""")

level(W6, "level-60-resource-requests-missing",
"HPA Reports Unknown Metrics",
"HPA can't calculate CPU utilization because pods have no resource requests defined",
"Add CPU resource requests to the deployment so HPA can function",
250, "intermediate", "15m",
["HPA","metrics","resourceRequests","autoscaling"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: scalable-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: scalable-app
  template:
    metadata:
      labels:
        app: scalable-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        # ❌ No resource requests — HPA cannot calculate CPU%
        ports:
        - containerPort: 80
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: scalable-app-hpa
  namespace: k8squest
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: scalable-app
  minReplicas: 1
  maxReplicas: 5
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 50
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: scalable-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: scalable-app
  template:
    metadata:
      labels:
        app: scalable-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        ports:
        - containerPort: 80
        resources:
          requests:         # ✅ Required for HPA to calculate utilization %
            cpu: "100m"
            memory: "128Mi"
          limits:
            cpu: "500m"
            memory: "256Mi"
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: scalable-app-hpa
  namespace: k8squest
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: scalable-app
  minReplicas: 1
  maxReplicas: 5
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 50
""",
"""\
#!/bin/bash
echo "🔍 Checking HPA configuration..."
REQUESTS=$(kubectl get deploy scalable-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
HPA=$(kubectl get hpa scalable-app-hpa -n k8squest -o jsonpath='{.metadata.name}' 2>/dev/null)
if [[ -z "$REQUESTS" ]]; then
  echo "❌ No CPU requests set on deployment"
  exit 1
fi
if [[ -z "$HPA" ]]; then
  echo "❌ HPA not found"
  exit 1
fi
echo "✅ CPU requests=$REQUESTS, HPA exists"
echo "HPA status:"
kubectl get hpa scalable-app-hpa -n k8squest
exit 0
""",
"The HPA for your deployment shows `<unknown>` for CPU metrics and isn't scaling properly.",
"Run `kubectl get hpa scalable-app-hpa -n k8squest`. If the TARGETS column shows `<unknown>/50%`, check the deployment: `kubectl get deploy scalable-app -n k8squest -o yaml | grep -A10 resources`.",
"HPA calculates CPU utilization as: `(current CPU usage) / (CPU request)`. Without a CPU `request` defined, the denominator is unknown, so HPA reports `<unknown>`. Add `resources.requests.cpu: '100m'` to the container spec.",
"""\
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
""")

print("\n=== World 7: Advanced Networking ===")
W7 = "world-7-advanced-networking"

level(W7, "level-61-ingress-tls",
"Ingress TLS Secret Not Found",
"Ingress references TLS secret that doesn't exist, HTTPS fails",
"Create the TLS secret and update ingress to reference it correctly",
250, "intermediate", "15m",
["Ingress","TLS","secrets","HTTPS"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-ingress
  namespace: k8squest
spec:
  tls:
  - hosts:
    - app.example.com
    secretName: wrong-tls-secret   # ❌ This secret doesn't exist
  rules:
  - host: app.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web-service
            port:
              number: 80
---
apiVersion: v1
kind: Service
metadata:
  name: web-service
  namespace: k8squest
spec:
  selector:
    app: web-app
  ports:
  - port: 80
    targetPort: 80
""",
"""\
---
# ✅ Create the TLS secret first (self-signed cert for demo)
apiVersion: v1
kind: Secret
metadata:
  name: app-tls-secret
  namespace: k8squest
type: kubernetes.io/tls
data:
  # Base64 encoded self-signed cert and key
  tls.crt: LS0tLS1CRUdJTiBDRVJUSUZJQ0FURS0tLS0tCk1JSUJrekNDQVRLZ0F3SUJBZ0lVWThVcFpPaCtjMENmMEN3OUxqOW91bFcvK1hBd0NnWUlLb1pJemowRUF3SXQKTU1BZUZXMHhPVEExTURJeE5qSXdNREJhTURBeEREQUtCZ05WQkFNVEEyZHZiakFRQWdFQU1CMEdDU3FHU0liMwpEUUVKQVJZT1lXMWhRSE42WVhRdVkyOXRNQjBHQTFVZERnUVdCQlFLNXVTbzZBTGJBMnlLS3NJZ29JaVVQL2UxCkRqQVRCZ05WSFNVRUREQUtCZ2dyQmdFRkJRY0RBVEFMQmdOVkhROEVCQU1DQlBBd0VRWURWUjBSQkFvd0NJSUcKWVc1bmFXNTRNQ01HQ1NxR1NJYjNEUUVCQlFBRGdZRUFaSzV4bE5ZeElkdGV5dDhWejBqdERJM2ZSZGZjVUZjNgpyQU9UNzVQM01HaldQV0lJWU1uTVBBY1dCbFpWbWlwYTdEZHVlcTBaendndEFsWkE4WlpHdGl1RDBWTWxVSVpMCkFLMjlpMHBZUEdQYlBhSFNOWXhoSW9VZW9jaHI3dE00WVg0dTBKZ3B0TTZPajFiRW9qSEVrMjZnPT0KLS0tLS1FTkQgQ0VSVElGSUNBVEUtLS0tLQo=
  tls.key: LS0tLS1CRUdJTiBFQyBQUklWQVRFIEtFWS0tLS0tCk1IUUNBUUVFSUhLMWxncWFGQkU4MlcxbFJtVjVwKzJaWUdhb0NTRUV0QVl6ZTh3ZC9OM1lvQW9HQ0NxR1NNNDkKQXdFSG9VUURRZ0FFSEhJNzRPY3FubjZiWXlTR1lHQlFxMW83aGFJR25ZZjBOdHJ4dGZpMkhnM0J5Skl6NDNZNAprWmpKcCtLaHhCc2R0cklUVU56L2t5MmtTTVZXWlR0bTZRPT0KLS0tLS1FTkQgRUMgUFJJVkFURSBLRVktLS0tLQo=
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-ingress
  namespace: k8squest
spec:
  tls:
  - hosts:
    - app.example.com
    secretName: app-tls-secret   # ✅ References the correct secret
  rules:
  - host: app.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web-service
            port:
              number: 80
---
apiVersion: v1
kind: Service
metadata:
  name: web-service
  namespace: k8squest
spec:
  selector:
    app: web-app
  ports:
  - port: 80
    targetPort: 80
""",
"""\
#!/bin/bash
echo "🔍 Checking Ingress TLS configuration..."
SECRET=$(kubectl get ingress web-ingress -n k8squest -o jsonpath='{.spec.tls[0].secretName}' 2>/dev/null)
if [[ -z "$SECRET" ]]; then echo "❌ Ingress not found"; exit 1; fi
EXISTS=$(kubectl get secret "$SECRET" -n k8squest -o jsonpath='{.type}' 2>/dev/null)
if [[ "$EXISTS" == "kubernetes.io/tls" ]]; then
  echo "✅ Ingress TLS secret '$SECRET' exists and is type kubernetes.io/tls"
  exit 0
else
  echo "❌ TLS secret '$SECRET' not found or wrong type: $EXISTS"
  exit 1
fi
""",
"Your Ingress has TLS configured but HTTPS connections are failing with certificate errors.",
"Run `kubectl describe ingress web-ingress -n k8squest` and look at the TLS section. Then check if the referenced secret exists: `kubectl get secret <secret-name> -n k8squest`.",
"The Ingress references `wrong-tls-secret` which doesn't exist. Create a `kubernetes.io/tls` type Secret named `app-tls-secret` with `tls.crt` and `tls.key` fields, then update the Ingress `secretName` to `app-tls-secret`.",
"""\
# 🎓 Mission Debrief: Ingress TLS Secret Not Found

## What Happened
Kubernetes Ingress TLS requires a Secret of type `kubernetes.io/tls` containing a valid certificate and private key. When the referenced secret doesn't exist, the ingress controller can't configure HTTPS.

## TLS Secret Format

```yaml
apiVersion: v1
kind: Secret
type: kubernetes.io/tls
metadata:
  name: my-tls-secret
  namespace: my-namespace   # Must be SAME namespace as Ingress!
data:
  tls.crt: <base64 encoded certificate>
  tls.key: <base64 encoded private key>
```

## Creating TLS Secrets

**From files:**
```bash
kubectl create secret tls my-tls \
  --cert=path/to/tls.crt \
  --key=path/to/tls.key \
  -n k8squest
```

**Self-signed (for testing):**
```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout tls.key -out tls.crt -subj "/CN=app.example.com"
kubectl create secret tls app-tls \
  --cert=tls.crt --key=tls.key -n k8squest
```

**Using cert-manager (production):**
```yaml
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: app-cert
spec:
  secretName: app-tls-secret
  issuerRef:
    name: letsencrypt-prod
  dnsNames:
  - app.example.com
```

## Important Notes
- Secret MUST be in the same namespace as the Ingress
- Secret type must be `kubernetes.io/tls` (not generic)
- Certificate CN or SAN must match the Ingress host

## Real-World Incident

An ops team rotated their TLS certificates but created the new secret with a different name. The old secret expired, HTTPS stopped working. All API calls from mobile apps (which enforced HTTPS) failed for 45 minutes.

## Interview Questions

**Q: "How do you automate TLS certificate management in Kubernetes?"**
**A:** Use cert-manager with Let's Encrypt. Deploy cert-manager, create an Issuer/ClusterIssuer, then annotate your Ingress with `cert-manager.io/cluster-issuer: letsencrypt-prod` and cert-manager automatically creates and renews the secret.

## Commands

```bash
kubectl get secret -n k8squest --field-selector type=kubernetes.io/tls
kubectl describe ingress web-ingress -n k8squest
kubectl create secret tls my-tls --cert=cert.crt --key=key.key -n k8squest
```
""")

level(W7, "level-62-networkpolicy-dns",
"NetworkPolicy Blocks DNS Queries",
"Egress NetworkPolicy blocks port 53 causing all service DNS resolution to fail",
"Update NetworkPolicy to allow DNS egress on port 53 to kube-dns",
300, "advanced", "20m",
["NetworkPolicy","DNS","egress","kube-dns","CoreDNS"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: restrict-egress
  namespace: k8squest
spec:
  podSelector: {}   # Applies to ALL pods in namespace
  policyTypes:
  - Egress
  egress:
  - ports:
    - port: 8080    # Only allow port 8080 egress
      protocol: TCP
  # ❌ Missing DNS egress rule! Port 53 blocked → service names unresolvable
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: restrict-egress
  namespace: k8squest
spec:
  podSelector: {}
  policyTypes:
  - Egress
  egress:
  # ✅ Allow DNS queries to kube-dns (CoreDNS)
  - ports:
    - port: 53
      protocol: UDP
    - port: 53
      protocol: TCP
  # Allow app traffic
  - ports:
    - port: 8080
      protocol: TCP
""",
"""\
#!/bin/bash
echo "🔍 Checking NetworkPolicy for DNS egress..."
NP=$(kubectl get networkpolicy restrict-egress -n k8squest -o jsonpath='{.spec.egress}' 2>/dev/null)
if [[ -z "$NP" ]]; then echo "❌ NetworkPolicy not found"; exit 1; fi
if echo "$NP" | grep -q "53"; then
  echo "✅ NetworkPolicy allows DNS (port 53)!"
  exit 0
else
  echo "❌ NetworkPolicy does NOT allow DNS port 53"
  echo "Current egress rules: $NP"
  exit 1
fi
""",
"Pods in your namespace can't resolve any service names. DNS lookups are failing.",
"Run `kubectl exec -n k8squest <any-pod> -- nslookup kubernetes.default` to confirm DNS is broken. Then check: `kubectl get networkpolicy -n k8squest` — does the policy allow port 53?",
"Your egress NetworkPolicy blocks all traffic except port 8080. DNS resolution uses port 53 (UDP and TCP) to reach CoreDNS. Add an egress rule allowing port 53 UDP and TCP. Without this, service names can't resolve to IPs.",
"""\
# 🎓 Mission Debrief: NetworkPolicy Blocks DNS

## What Happened
When you add an Egress NetworkPolicy, it creates an explicit whitelist — only listed traffic is allowed. Port 53 (DNS) must be explicitly allowed. Without it, pods can't resolve service names like `web-service.k8squest.svc.cluster.local`.

## DNS in Kubernetes

```
Pod needs to connect to "backend-service"
        ↓
Pod queries CoreDNS (kube-dns) on port 53 UDP
        ↓  ← BLOCKED if no egress rule for port 53
CoreDNS returns: 10.96.100.50 (ClusterIP)
        ↓
Pod connects to 10.96.100.50
```

## Required Egress for Most Apps

```yaml
egress:
# DNS (ALWAYS required with egress policies)
- ports:
  - port: 53
    protocol: UDP
  - port: 53
    protocol: TCP
# API server (if pod needs to call K8s API)
- ports:
  - port: 443
    protocol: TCP
  to:
  - ipBlock:
      cidr: <API-server-CIDR>
# Your app's dependencies
- ports:
  - port: 5432   # PostgreSQL
    protocol: TCP
```

## The "Default Deny" Pattern

A common security pattern is:
1. Add a "default deny" NetworkPolicy (empty egress/ingress rules)
2. Add specific "allow" policies for required traffic
3. ALWAYS include DNS in egress allows

```yaml
# Default deny all
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
  # No ingress/egress rules = deny all
```

## Real-World Incident

A security team implemented namespace isolation with `deny-all-egress`. They forgot to add DNS. All 40 microservices in the namespace failed immediately as none could resolve service names. 35-minute outage.

## Interview Questions

**Q: "Why must DNS be explicitly allowed in egress NetworkPolicies?"**
**A:** NetworkPolicies are additive whitelists. Once an Egress policy exists, only explicitly listed traffic is allowed. DNS (port 53) is not special — it must be whitelisted like any other port.

**Q: "What IP does CoreDNS run on?"**
**A:** Typically `10.96.0.10` (kube-dns service ClusterIP). You can verify with `kubectl get svc kube-dns -n kube-system`.

## Commands

```bash
# Test DNS from inside a pod
kubectl run test-dns --image=busybox:1.36 -n k8squest --rm -it -- nslookup kubernetes.default

# Check CoreDNS service IP
kubectl get svc kube-dns -n kube-system

# View NetworkPolicy
kubectl describe networkpolicy restrict-egress -n k8squest
```
""")

level(W7, "level-63-multiport-service",
"Multi-Port Service Missing Names",
"Service with multiple ports doesn't have name fields (required by Kubernetes)",
"Add name fields to each port in the Service spec",
150, "beginner", "8m",
["Service","ports","multiport"],
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: web-service
  namespace: k8squest
spec:
  selector:
    app: web-app
  ports:
  - port: 80       # ❌ No 'name' field
    targetPort: 80
    protocol: TCP
  - port: 443      # ❌ No 'name' field
    targetPort: 443
    protocol: TCP
  # Kubernetes REQUIRES name field when multiple ports defined
""",
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: web-service
  namespace: k8squest
spec:
  selector:
    app: web-app
  ports:
  - name: http      # ✅ Name required for multi-port services
    port: 80
    targetPort: 80
    protocol: TCP
  - name: https     # ✅ Each port needs a unique name
    port: 443
    targetPort: 443
    protocol: TCP
""",
"""\
#!/bin/bash
echo "🔍 Checking Service port names..."
PORTS=$(kubectl get svc web-service -n k8squest -o jsonpath='{.spec.ports}' 2>/dev/null)
if [[ -z "$PORTS" ]]; then echo "❌ Service not found"; exit 1; fi
P1=$(kubectl get svc web-service -n k8squest -o jsonpath='{.spec.ports[0].name}' 2>/dev/null)
P2=$(kubectl get svc web-service -n k8squest -o jsonpath='{.spec.ports[1].name}' 2>/dev/null)
if [[ -n "$P1" && -n "$P2" ]]; then
  echo "✅ Service ports have names: port[0]=$P1, port[1]=$P2"
  exit 0
else
  echo "❌ Service ports missing names: port[0]='$P1' port[1]='$P2'"
  exit 1
fi
""",
"Your Service with multiple ports was rejected by Kubernetes API with a validation error.",
"Try creating the service and read the error message carefully. Kubernetes will tell you exactly what's wrong with the validation error. Check the Kubernetes docs for Service spec requirements.",
"When a Service defines more than one port, each port MUST have a unique `name` field. Add `name: http` to the port 80 entry and `name: https` to the port 443 entry.",
"""\
# 🎓 Mission Debrief: Multi-Port Service Missing Names

## What Happened
Kubernetes requires that each port in a Service has a `name` field when the Service has multiple ports. This is a strict API validation rule.

## Service Port Rules

| Ports | Name Required? |
|-------|---------------|
| 1 port | Optional |
| 2+ ports | **Required** (must be unique) |

## Why Names Matter

Port names enable:
1. **Ingress** backends to reference ports by name instead of number
2. **istio** and service meshes to identify traffic protocols
3. **Endpoint discovery** to match ports when pod and service port numbers differ

```yaml
# Ingress can reference by name:
backend:
  service:
    name: web-service
    port:
      name: http   # ← references the named port
```

## Port Name Conventions

The name you choose matters for protocol detection in some tools:

| Name prefix | Protocol hint |
|-------------|--------------|
| `http` | HTTP/1.1 |
| `https` | HTTPS |
| `grpc` | gRPC |
| `tcp` | Raw TCP |
| `h2c` | HTTP/2 cleartext |

## Interview Questions

**Q: "Can two ports in the same Service have the same name?"**
**A:** No. Port names must be unique within a Service.

**Q: "Why use named ports instead of port numbers in Ingress?"**
**A:** Named ports are more resilient to port number changes and more readable.

## Commands

```bash
kubectl apply -f service.yaml  # See validation error
kubectl describe svc web-service -n k8squest
kubectl get svc web-service -n k8squest -o yaml
```
""")

level(W7, "level-64-externalname-service",
"ExternalName Service Wrong DNS Target",
"ExternalName service points to wrong hostname causing connection failures",
"Fix the externalName to point to the correct internal service DNS name",
200, "intermediate", "10m",
["Service","ExternalName","DNS","service-discovery"],
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: database
  namespace: k8squest
spec:
  type: ExternalName
  externalName: wrong-db.external.example.com   # ❌ Wrong hostname
  # Should point to internal mysql service
""",
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: database
  namespace: k8squest
spec:
  type: ExternalName
  externalName: mysql.database.svc.cluster.local  # ✅ Correct internal DNS
  # Apps can now use 'database' and it resolves to the mysql service
""",
"""\
#!/bin/bash
echo "🔍 Checking ExternalName service..."
EXTNAME=$(kubectl get svc database -n k8squest -o jsonpath='{.spec.externalName}' 2>/dev/null)
TYPE=$(kubectl get svc database -n k8squest -o jsonpath='{.spec.type}' 2>/dev/null)
if [[ -z "$EXTNAME" ]]; then echo "❌ Service not found"; exit 1; fi
if [[ "$TYPE" == "ExternalName" && "$EXTNAME" != *"wrong"* ]]; then
  echo "✅ ExternalName service points to: $EXTNAME"
  exit 0
else
  echo "❌ ExternalName=$EXTNAME Type=$TYPE"
  exit 1
fi
""",
"Applications trying to connect to 'database' service are getting DNS resolution failures.",
"Run `kubectl get svc database -n k8squest -o yaml` and look at the `externalName` field. An ExternalName service is essentially a DNS CNAME alias — where is it currently pointing?",
"The ExternalName service is a DNS alias. Change `externalName` from `wrong-db.external.example.com` to `mysql.database.svc.cluster.local` (the internal K8s DNS name for the mysql service in the database namespace).",
"""\
# 🎓 Mission Debrief: ExternalName Service Wrong DNS Target

## What Happened
An ExternalName Service is a DNS alias (CNAME). When pods query the service name, CoreDNS returns the CNAME target. A wrong target means all connections fail.

## ExternalName Service Use Cases

```
App queries: database.k8squest.svc.cluster.local
                        ↓  (CNAME redirect)
         mysql.database.svc.cluster.local
```

**1. Cross-namespace service access (alias):**
```yaml
# In namespace "frontend", create alias for backend service
spec:
  type: ExternalName
  externalName: api.backend.svc.cluster.local
```

**2. External database abstraction:**
```yaml
# Point to managed DB outside cluster
spec:
  type: ExternalName
  externalName: mydb.us-east-1.rds.amazonaws.com
```

**3. Migration strategy:**
Start pointing at external, then flip to internal without changing app code.

## ExternalName Limitations
- No port mapping (unlike ClusterIP services)
- No load balancing
- Only works for TCP/UDP (not HTTP-specific features)
- TLS certificates may not match CNAME

## Kubernetes DNS Format

```
<service>.<namespace>.svc.<cluster-domain>
   mysql  . database  .svc.cluster.local
```

Shortcuts (within same namespace):
- Just `mysql` works within `database` namespace
- `mysql.database` works from any namespace

## Interview Questions

**Q: "How do you migrate from an external database to an in-cluster one with zero app changes?"**
**A:** Use ExternalName service during migration. Initially point to external DB, then update externalName to the in-cluster service once migration is complete. Apps never change their connection string.

## Commands

```bash
kubectl get svc -n k8squest
kubectl describe svc database -n k8squest
kubectl run test --image=busybox:1.36 -n k8squest --rm -it -- nslookup database
```
""")

level(W7, "level-65-pod-dns-config",
"Pod Using Wrong Custom DNS Server",
"Pod dnsConfig overrides nameserver to non-existent IP, all DNS fails",
"Fix or remove the custom dnsConfig so pod can resolve service names",
200, "intermediate", "10m",
["DNS","dnsConfig","CoreDNS","pods"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: custom-dns-pod
  namespace: k8squest
spec:
  dnsPolicy: None   # ❌ None means ONLY use dnsConfig, not cluster DNS
  dnsConfig:
    nameservers:
    - 1.2.3.4      # ❌ Fake/unreachable DNS server
    searches:
    - k8squest.svc.cluster.local
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh","-c","nslookup kubernetes.default; sleep 3600"]
    resources:
      requests:
        cpu: "10m"
        memory: "16Mi"
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: custom-dns-pod
  namespace: k8squest
spec:
  dnsPolicy: ClusterFirst   # ✅ Use cluster DNS (CoreDNS) first
  dnsConfig:
    nameservers:
    - 10.96.0.10    # ✅ CoreDNS ClusterIP (verify with: kubectl get svc kube-dns -n kube-system)
    searches:
    - k8squest.svc.cluster.local
    - svc.cluster.local
    - cluster.local
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh","-c","nslookup kubernetes.default; sleep 3600"]
    resources:
      requests:
        cpu: "10m"
        memory: "16Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking pod DNS config..."
PHASE=$(kubectl get pod custom-dns-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
DNS=$(kubectl get pod custom-dns-pod -n k8squest -o jsonpath='{.spec.dnsPolicy}' 2>/dev/null)
NS=$(kubectl get pod custom-dns-pod -n k8squest -o jsonpath='{.spec.dnsConfig.nameservers[0]}' 2>/dev/null)
if [[ -z "$PHASE" ]]; then echo "❌ Pod not found"; exit 1; fi
if [[ "$DNS" != "None" || ("$DNS" == "None" && "$NS" != "1.2.3.4") ]]; then
  echo "✅ DNS config fixed: policy=$DNS, nameserver=$NS, phase=$PHASE"
  exit 0
else
  echo "❌ Pod still using bad DNS: policy=$DNS, nameserver=$NS"
  exit 1
fi
""",
"Your pod starts but immediately fails when trying to connect to any services. DNS lookups are timing out.",
"Run `kubectl exec custom-dns-pod -n k8squest -- cat /etc/resolv.conf` to see the DNS configuration inside the pod. What nameserver is it using?",
"The pod has `dnsPolicy: None` which ignores cluster DNS entirely, and `dnsConfig.nameservers: [1.2.3.4]` which is unreachable. Fix: change `dnsPolicy: ClusterFirst` and update nameserver to the CoreDNS IP (`kubectl get svc kube-dns -n kube-system -o jsonpath='{.spec.clusterIP}'`).",
"""\
# 🎓 Mission Debrief: Pod Using Wrong Custom DNS Server

## What Happened
`dnsPolicy: None` tells Kubernetes to ignore all default DNS settings. The pod only uses what's in `dnsConfig`. With a wrong nameserver, all DNS fails.

## DNS Policies

| Policy | Behavior |
|--------|---------|
| `ClusterFirst` | CoreDNS first, then host DNS (default) |
| `ClusterFirstWithHostNet` | Like ClusterFirst but for hostNetwork pods |
| `Default` | Uses node's `/etc/resolv.conf` |
| `None` | Only use `dnsConfig` (very custom) |

## When to Use dnsConfig

```yaml
# Add custom search domains (keep ClusterFirst):
dnsPolicy: ClusterFirst
dnsConfig:
  searches:
  - mycompany.internal
  options:
  - name: ndots
    value: "2"
```

## /etc/resolv.conf in a Pod

Normal pod:
```
nameserver 10.96.0.10
search k8squest.svc.cluster.local svc.cluster.local cluster.local
options ndots:5
```

## Real-World Incident

A team needed to add a corporate DNS server for internal domain resolution. They changed `dnsPolicy: None` and listed only the corporate DNS server, forgetting CoreDNS. All Kubernetes service names stopped resolving.

**Fix:** Keep `dnsPolicy: ClusterFirst` and add the corporate DNS as a fallback in CoreDNS Corefile.

## Interview Questions

**Q: "How do you add custom DNS entries for all pods in a cluster?"**
**A:** Edit the CoreDNS ConfigMap in kube-system. Add a `hosts` plugin block or rewrite rules.

**Q: "What's ndots:5 and why does Kubernetes set it?"**
**A:** ndots:5 means if a hostname has fewer than 5 dots, the search domains are tried first. This allows `mysql` to resolve as `mysql.k8squest.svc.cluster.local` automatically.

## Commands

```bash
# Check CoreDNS IP
kubectl get svc kube-dns -n kube-system

# Check DNS from inside pod
kubectl exec custom-dns-pod -n k8squest -- cat /etc/resolv.conf
kubectl exec custom-dns-pod -n k8squest -- nslookup kubernetes.default
```
""")

level(W7, "level-66-service-wrong-targetport",
"Service TargetPort Doesn't Match Container",
"Service routes to port 8080 but nginx container listens on port 80",
"Fix the Service targetPort to match the actual container port",
150, "beginner", "8m",
["Service","targetPort","containerPort","port-mapping"],
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
  namespace: k8squest
spec:
  selector:
    app: nginx-app
  ports:
  - port: 80
    targetPort: 8080   # ❌ Wrong! nginx listens on port 80, not 8080
    protocol: TCP
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: nginx-app
  template:
    metadata:
      labels:
        app: nginx-app
    spec:
      containers:
      - name: nginx
        image: nginx:1.25
        ports:
        - containerPort: 80   # App listens on 80
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
  namespace: k8squest
spec:
  selector:
    app: nginx-app
  ports:
  - port: 80
    targetPort: 80   # ✅ Matches container port 80
    protocol: TCP
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: nginx-app
  template:
    metadata:
      labels:
        app: nginx-app
    spec:
      containers:
      - name: nginx
        image: nginx:1.25
        ports:
        - containerPort: 80
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking Service targetPort..."
TARGET=$(kubectl get svc nginx-service -n k8squest -o jsonpath='{.spec.ports[0].targetPort}' 2>/dev/null)
if [[ -z "$TARGET" ]]; then echo "❌ Service not found"; exit 1; fi
if [[ "$TARGET" == "80" ]]; then
  echo "✅ Service targetPort=80 matches nginx container port"
  exit 0
else
  echo "❌ Service targetPort=$TARGET but nginx listens on 80"
  exit 1
fi
""",
"Your nginx pods are Running and healthy, but requests through the Service are getting 'Connection refused'.",
"Run `kubectl get svc nginx-service -n k8squest -o yaml` and look at `targetPort`. Then check what port the nginx container actually listens on with `kubectl get deploy nginx-app -n k8squest -o yaml | grep containerPort`.",
"The Service has `targetPort: 8080` but nginx listens on port 80. Change `targetPort: 80` to match the container. Port = the port clients use to reach the Service. targetPort = the port on the pod the traffic is forwarded to.",
"""\
# 🎓 Mission Debrief: Service TargetPort Mismatch

## What Happened
Three different port concepts in Kubernetes Services:

```
Client → Service.port → (NAT) → Pod.targetPort
  80          80                       8080  ← MISMATCH causes "Connection refused"
  80          80                       80   ← CORRECT
```

## Port vs TargetPort vs ContainerPort

| Field | Location | Meaning |
|-------|----------|---------|
| `port` | Service spec | Port clients connect to |
| `targetPort` | Service spec | Port on the pod |
| `containerPort` | Container spec | Informational only (not enforced) |

**containerPort is just documentation!** It doesn't actually open/close any ports. The container port is whatever port the process listens on. containerPort just makes it explicit.

## Named Port Trick

You can use named ports to avoid numeric mistakes:

```yaml
# In Deployment:
ports:
- name: http
  containerPort: 80

# In Service:
ports:
- port: 80
  targetPort: http   # ← references the named port
```

If the container port number changes, update only the Deployment. The Service automatically picks up the new port via the name.

## Real-World Incident

A team deployed a new microservice that was supposed to run on port 8080. They wrote the Service first (targetPort: 8080), then a junior dev wrote the Deployment with containerPort: 3000. Connection refused for all users.

## Interview Questions

**Q: "Does containerPort: 80 actually open port 80 on the container?"**
**A:** No. containerPort is purely informational/documentation. The port is opened by whatever process runs in the container. containerPort doesn't configure any firewall rules.

## Commands

```bash
kubectl get svc nginx-service -n k8squest -o yaml
kubectl get endpoints nginx-service -n k8squest  # Shows actual pod IPs:ports
kubectl exec -n k8squest <pod> -- netstat -tlnp  # What ports is container listening on?
```
""")

level(W7, "level-67-ingress-pathtype",
"Ingress Path Not Matching Requests",
"Ingress uses Exact pathType but app needs Prefix matching",
"Change pathType from Exact to Prefix to route all paths under /api",
200, "intermediate", "10m",
["Ingress","pathType","routing","prefix","exact"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: api-ingress
  namespace: k8squest
spec:
  rules:
  - host: api.example.com
    http:
      paths:
      - path: /api
        pathType: Exact   # ❌ Only matches exactly '/api', not '/api/users' or '/api/orders'
        backend:
          service:
            name: api-service
            port:
              number: 8080
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: api-ingress
  namespace: k8squest
spec:
  rules:
  - host: api.example.com
    http:
      paths:
      - path: /api
        pathType: Prefix   # ✅ Matches '/api', '/api/users', '/api/orders', etc.
        backend:
          service:
            name: api-service
            port:
              number: 8080
""",
"""\
#!/bin/bash
echo "🔍 Checking Ingress pathType..."
PT=$(kubectl get ingress api-ingress -n k8squest -o jsonpath='{.spec.rules[0].http.paths[0].pathType}' 2>/dev/null)
if [[ -z "$PT" ]]; then echo "❌ Ingress not found"; exit 1; fi
if [[ "$PT" == "Prefix" ]]; then
  echo "✅ Ingress pathType=Prefix — routes all paths under /api"
  exit 0
else
  echo "❌ Ingress pathType=$PT (should be Prefix)"
  exit 1
fi
""",
"Requests to /api work but requests to /api/users, /api/products return 404 from the Ingress layer.",
"Check `kubectl get ingress api-ingress -n k8squest -o yaml` and look at the `pathType` field. What does `Exact` matching do vs `Prefix`?",
"Change `pathType: Exact` to `pathType: Prefix`. Exact only matches the literal path `/api`. Prefix matches `/api` and everything that starts with `/api/`.",
"""\
# 🎓 Mission Debrief: Ingress Path Not Matching

## What Happened
Kubernetes Ingress supports three pathType values that determine how the path field is matched against incoming requests.

## PathType Comparison

| pathType | Path: /api | Matches |
|----------|-----------|---------|
| Exact | /api | Only `/api` exactly |
| Prefix | /api | `/api`, `/api/`, `/api/users`, `/api/v2/items` |
| ImplementationSpecific | /api | Depends on ingress controller |

## Prefix Matching Rules

```
path: /api/v1
Matches:  /api/v1, /api/v1/, /api/v1/users, /api/v1/orders/123
No match: /api, /api/v2, /api-v1
```

The longest matching path wins when multiple rules exist.

## Common Ingress Routing Patterns

```yaml
# Route by path prefix (most common)
- path: /api
  pathType: Prefix
  backend: {service: {name: api, port: {number: 8080}}}
- path: /
  pathType: Prefix
  backend: {service: {name: web, port: {number: 80}}}

# Exact match for health check
- path: /healthz
  pathType: Exact
  backend: {service: {name: web, port: {number: 80}}}
```

## Interview Questions

**Q: "How does Ingress determine which rule to use when multiple paths match?"**
**A:** Longest matching path wins. Exact matches take priority over Prefix matches of the same length.

**Q: "What's ImplementationSpecific pathType?"**
**A:** Behavior is defined by the ingress controller. NGINX uses its own regex. This is useful for advanced routing but makes configs less portable.

## Commands

```bash
kubectl get ingress -n k8squest
kubectl describe ingress api-ingress -n k8squest
```
""")

level(W7, "level-68-ingress-class",
"Ingress Class Not Found",
"Ingress uses wrong ingressClassName causing ingress controller to ignore it",
"Fix the ingressClassName to match the installed ingress controller",
200, "intermediate", "10m",
["Ingress","IngressClass","nginx","ingress-controller"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: my-ingress
  namespace: k8squest
spec:
  ingressClassName: "nginx-wrong"   # ❌ No ingress class named 'nginx-wrong' exists
  rules:
  - host: myapp.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: my-service
            port:
              number: 80
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: my-ingress
  namespace: k8squest
spec:
  ingressClassName: "nginx"   # ✅ Use the correct installed ingress class
  rules:
  - host: myapp.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: my-service
            port:
              number: 80
""",
"""\
#!/bin/bash
echo "🔍 Checking IngressClass..."
CLASS=$(kubectl get ingress my-ingress -n k8squest -o jsonpath='{.spec.ingressClassName}' 2>/dev/null)
if [[ -z "$CLASS" ]]; then echo "❌ Ingress not found"; exit 1; fi
if [[ "$CLASS" != *"wrong"* ]]; then
  echo "✅ Ingress uses class: $CLASS"
  exit 0
else
  echo "❌ Ingress uses non-existent class: $CLASS"
  echo "Available classes: $(kubectl get ingressclass 2>/dev/null || echo 'none')"
  exit 1
fi
""",
"Your Ingress was created successfully but traffic isn't being routed. The Ingress address field is empty.",
"Run `kubectl get ingress my-ingress -n k8squest` and check the ADDRESS column (empty = not picked up). Then run `kubectl get ingressclass` to see which ingress classes actually exist.",
"The `ingressClassName: nginx-wrong` doesn't match any installed ingress controller. Run `kubectl get ingressclass` to find the correct name (usually `nginx`). Update the Ingress `ingressClassName` field to match.",
"""\
# 🎓 Mission Debrief: Ingress Class Not Found

## What Happened
Multiple ingress controllers can coexist in a cluster. The `ingressClassName` field tells Kubernetes which controller should handle this Ingress. A wrong class means no controller picks it up, so no routing happens.

## IngressClass Architecture

```
Cluster has:
  IngressClass "nginx"  → nginx-ingress-controller pod
  IngressClass "traefik" → traefik pod

Ingress A: ingressClassName: nginx   → handled by nginx
Ingress B: ingressClassName: traefik → handled by traefik
Ingress C: ingressClassName: unknown → IGNORED by all controllers
```

## Finding Available IngressClasses

```bash
kubectl get ingressclass
# NAME    CONTROLLER                             PARAMETERS
# nginx   k8s.io/ingress-nginx                   <none>
```

## Default IngressClass

If an IngressClass has annotation `ingressclass.kubernetes.io/is-default-class: "true"`, ingresses without `ingressClassName` use it automatically.

```bash
kubectl get ingressclass -o yaml | grep -A2 is-default-class
```

## Legacy Method (Annotation)

Pre-1.18 used annotation instead of spec field:
```yaml
# Old way (still works in many controllers):
annotations:
  kubernetes.io/ingress.class: "nginx"
```

## Real-World Incident

A team installed Traefik ingress alongside their existing NGINX ingress. An engineer then created a new Ingress without specifying ingressClassName. It defaulted to an old annotation style for NGINX, but the new cluster had both controllers. 2 days of debugging routing issues.

## Interview Questions

**Q: "How do you run multiple ingress controllers in the same cluster?"**
**A:** Create separate IngressClass objects for each controller, specify `ingressClassName` on each Ingress, and ensure each controller only watches its own class.

## Commands

```bash
kubectl get ingressclass
kubectl describe ingress my-ingress -n k8squest
kubectl get ingress my-ingress -n k8squest  # Check ADDRESS column
```
""")

level(W7, "level-69-headless-service-selector",
"Headless Service Has Wrong Selector",
"Headless Service selector doesn't match pod labels, returns no endpoints",
"Fix the Service selector to match the actual pod labels",
200, "intermediate", "10m",
["Service","headless","selector","DNS","StatefulSet"],
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: mysql-headless
  namespace: k8squest
spec:
  clusterIP: None   # Headless service
  selector:
    app: mysql-wrong   # ❌ Pods have label 'app: mysql' (without -wrong)
  ports:
  - port: 3306
    targetPort: 3306
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: mysql
  namespace: k8squest
spec:
  serviceName: mysql-headless
  replicas: 1
  selector:
    matchLabels:
      app: mysql   # Correct label
  template:
    metadata:
      labels:
        app: mysql
    spec:
      containers:
      - name: mysql
        image: mysql:8.0
        env:
        - name: MYSQL_ROOT_PASSWORD
          value: "testpassword"
        resources:
          requests:
            cpu: "100m"
            memory: "256Mi"
""",
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: mysql-headless
  namespace: k8squest
spec:
  clusterIP: None
  selector:
    app: mysql   # ✅ Matches StatefulSet pod label
  ports:
  - port: 3306
    targetPort: 3306
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: mysql
  namespace: k8squest
spec:
  serviceName: mysql-headless
  replicas: 1
  selector:
    matchLabels:
      app: mysql
  template:
    metadata:
      labels:
        app: mysql
    spec:
      containers:
      - name: mysql
        image: mysql:8.0
        env:
        - name: MYSQL_ROOT_PASSWORD
          value: "testpassword"
        resources:
          requests:
            cpu: "100m"
            memory: "256Mi"
""",
"""\
#!/bin/bash
echo "🔍 Checking headless service endpoints..."
SELECTOR=$(kubectl get svc mysql-headless -n k8squest -o jsonpath='{.spec.selector.app}' 2>/dev/null)
ENDPOINTS=$(kubectl get endpoints mysql-headless -n k8squest -o jsonpath='{.subsets}' 2>/dev/null)
if [[ -z "$SELECTOR" ]]; then echo "❌ Service not found"; exit 1; fi
if [[ "$SELECTOR" == "mysql" && -n "$ENDPOINTS" ]]; then
  echo "✅ Headless service selector=app:$SELECTOR, endpoints found!"
  exit 0
else
  echo "❌ selector=app:$SELECTOR, endpoints='$ENDPOINTS'"
  kubectl get endpoints mysql-headless -n k8squest
  exit 1
fi
""",
"Your StatefulSet pods are running but DNS lookups for individual pod addresses return nothing.",
"Run `kubectl get endpoints mysql-headless -n k8squest`. Are there any endpoints listed? Then compare the service selector with the pod labels: `kubectl get pod -n k8squest -l app=mysql`.",
"The Service selector is `app: mysql-wrong` but pods have `app: mysql`. Fix the Service selector to `app: mysql`. For headless services, this is critical — the endpoints are what DNS returns for `mysql-0.mysql-headless.k8squest.svc.cluster.local`.",
"""\
# 🎓 Mission Debrief: Headless Service Has Wrong Selector

## What Happened
A Headless Service (clusterIP: None) has no virtual IP. Instead, DNS queries return the individual pod IPs directly. For this to work, the selector must match the pods. A wrong selector means zero endpoints, zero DNS results.

## Headless Service vs Regular Service

```
Regular Service (ClusterIP):
  DNS → 10.96.100.50 (virtual IP) → kube-proxy → Pod-A or Pod-B

Headless Service (clusterIP: None):
  DNS → [10.0.0.4, 10.0.0.5, 10.0.0.6] (actual pod IPs)
```

## Why Use Headless Services?

**StatefulSets** use them for stable pod DNS addresses:
```
mysql-0.mysql-headless.k8squest.svc.cluster.local → 10.0.0.4
mysql-1.mysql-headless.k8squest.svc.cluster.local → 10.0.0.5
mysql-2.mysql-headless.k8squest.svc.cluster.local → 10.0.0.6
```

**Use cases:**
- Database clustering (MySQL Group Replication, Cassandra, MongoDB ReplicaSet)
- Client-side load balancing
- Service discovery without kube-proxy

## StatefulSet + Headless Service Pattern

```yaml
# Service must be created BEFORE the StatefulSet
apiVersion: v1
kind: Service
metadata:
  name: mysql-headless  # ← matches StatefulSet.spec.serviceName
spec:
  clusterIP: None
  selector:
    app: mysql  # ← must match pod labels
---
apiVersion: apps/v1
kind: StatefulSet
spec:
  serviceName: mysql-headless  # ← references the service
```

## Interview Questions

**Q: "What's the DNS name pattern for StatefulSet pods?"**
**A:** `<pod-name>.<headless-service>.<namespace>.svc.cluster.local`
Example: `mysql-0.mysql-headless.k8squest.svc.cluster.local`

**Q: "Why do StatefulSets need a headless service?"**
**A:** To give each pod a stable, predictable DNS identity. Each pod keeps its name (mysql-0, mysql-1) even if rescheduled.

## Commands

```bash
kubectl get endpoints mysql-headless -n k8squest
kubectl get pods -n k8squest --show-labels
kubectl run test --image=busybox -n k8squest --rm -it -- nslookup mysql-headless
```
""")

level(W7, "level-70-networkpolicy-cross-namespace",
"Cross-Namespace Traffic Blocked",
"NetworkPolicy allows only same-namespace ingress, blocking required cross-namespace traffic",
"Update NetworkPolicy to allow ingress from the 'monitoring' namespace",
300, "advanced", "20m",
["NetworkPolicy","namespaceSelector","cross-namespace","monitoring"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-internal
  namespace: k8squest
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  ingress:
  - from:
    - podSelector: {}   # ❌ Only allows pods from SAME namespace
    # Missing namespaceSelector for monitoring namespace
  # Result: Prometheus in 'monitoring' namespace can't scrape metrics!
""",
"""\
---
# First label the namespaces
apiVersion: v1
kind: Namespace
metadata:
  name: k8squest
  labels:
    kubernetes.io/metadata.name: k8squest
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-internal
  namespace: k8squest
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  ingress:
  - from:
    - podSelector: {}   # Allow same-namespace pods
  # ✅ Also allow from monitoring namespace
  - from:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: monitoring
""",
"""\
#!/bin/bash
echo "🔍 Checking NetworkPolicy cross-namespace rules..."
NP=$(kubectl get networkpolicy allow-internal -n k8squest -o jsonpath='{.spec.ingress}' 2>/dev/null)
if [[ -z "$NP" ]]; then echo "❌ NetworkPolicy not found"; exit 1; fi
if echo "$NP" | grep -q "namespaceSelector\\|monitoring"; then
  echo "✅ NetworkPolicy includes namespaceSelector for cross-namespace access!"
  exit 0
else
  echo "❌ NetworkPolicy missing namespaceSelector"
  kubectl get networkpolicy allow-internal -n k8squest -o yaml
  exit 1
fi
""",
"Your monitoring system (Prometheus) in a different namespace can't scrape metrics from your pods. Same-namespace traffic works fine.",
"Check `kubectl get networkpolicy -n k8squest -o yaml`. The policy currently allows `podSelector: {}` — but what namespace does that select from? How do you allow pods from a *different* namespace?",
"A `podSelector: {}` under `from` only matches pods in the SAME namespace. To allow traffic from another namespace, add a separate `from` entry with `namespaceSelector: {matchLabels: {kubernetes.io/metadata.name: monitoring}}`.",
"""\
# 🎓 Mission Debrief: Cross-Namespace Traffic Blocked

## What Happened
In NetworkPolicy, `podSelector` under `from` only matches pods in the **same namespace**. Cross-namespace traffic requires `namespaceSelector`.

## NetworkPolicy from Selector Semantics

```yaml
ingress:
- from:
  - podSelector: {}              # Same namespace only (all pods)
  - namespaceSelector:           # Different namespace
      matchLabels:
        name: monitoring

# OR — pods in monitoring namespace with specific labels:
- from:
  - namespaceSelector:
      matchLabels:
        name: monitoring
    podSelector:
      matchLabels:
        app: prometheus
```

## Logical AND vs OR in from

```yaml
# This is OR — pod in same ns, OR any pod in monitoring ns:
from:
- podSelector: {matchLabels: {app: internal}}
- namespaceSelector: {matchLabels: {name: monitoring}}

# This is AND — pod in monitoring ns WITH label app=prometheus:
from:
- namespaceSelector: {matchLabels: {name: monitoring}}
  podSelector: {matchLabels: {app: prometheus}}
```
(Same list item = AND; separate list items = OR)

## Common Cross-Namespace Patterns

**Allow monitoring:**
```yaml
- from:
  - namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: monitoring
```

**Allow ingress controller (nginx):**
```yaml
- from:
  - namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: ingress-nginx
```

## Namespace Labels

Kubernetes automatically adds `kubernetes.io/metadata.name: <ns-name>` to all namespaces (since 1.21). Use this for reliable namespace selection.

## Interview Questions

**Q: "How do you allow Prometheus to scrape all pods cluster-wide?"**
**A:** In each namespace, create a NetworkPolicy allowing ingress from the monitoring namespace: `namespaceSelector: {matchLabels: {kubernetes.io/metadata.name: monitoring}}`.

**Q: "What's the difference between a single from entry with both selectors vs separate entries?"**
**A:** Same entry = AND logic (pod must match both). Separate entries = OR logic (pod matches either selector).

## Commands

```bash
kubectl get networkpolicy -n k8squest
kubectl label namespace monitoring kubernetes.io/metadata.name=monitoring
kubectl describe networkpolicy allow-internal -n k8squest
```
""")

print("\nAll World 6-7 levels created!")
