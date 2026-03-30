#!/usr/bin/env python3
"""Generate K8sQuest levels 71-90 (Worlds 8-9)"""
import stat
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
    write(d/"mission.yaml", f'name: "{name}"\ndescription: "{desc}"\nobjective: "{obj}"\nxp: {xp}\ndifficulty: {diff}\nexpected_time: {time_}\nconcepts:\n' + "".join(f"  - {c}\n" for c in concepts))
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

print("=== World 8: Cluster Administration ===")
W8 = "world-8-cluster-administration"

level(W8,"level-71-node-cordon-scheduling",
"Pod Stuck Due to Bad NodeSelector",
"Deployment has nodeSelector for a non-existent label, all pods stay Pending",
"Remove the invalid nodeSelector so pods schedule normally",
200,"intermediate","12m",["nodeSelector","scheduling","node-labels"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      nodeSelector:
        disktype: ssd   # ❌ No nodes have this label — pods will be Pending forever
      containers:
      - name: web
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
  name: web-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      # ✅ Removed invalid nodeSelector — scheduler picks any available node
      containers:
      - name: web
        image: nginx:1.25
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "Checking deployment pods..."
READY=$(kubectl get deploy web-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
NS=$(kubectl get deploy web-app -n k8squest -o jsonpath='{.spec.template.spec.nodeSelector}' 2>/dev/null)
if [[ "$READY" -ge 2 && -z "$NS" ]]; then
  echo "✅ Deployment ready=$READY, nodeSelector removed!"
  exit 0
else
  echo "❌ ready=$READY nodeSelector=$NS"
  exit 1
fi
""",
"Your deployment pods are all Pending. Nothing appears wrong with the image or resource requests.",
"Run `kubectl describe pod -n k8squest -l app=web-app` and look at the Events. Then check `kubectl get nodes --show-labels` — do any nodes have the label the pod is requiring?",
"The pod has `nodeSelector: {disktype: ssd}` but no nodes have that label. Remove the `nodeSelector` block entirely from the Deployment spec. Run `kubectl get nodes --show-labels` to confirm what labels exist.",
"""\
# 🎓 Mission Debrief: Pod Stuck Due to Bad NodeSelector

## What Happened
`nodeSelector` is a hard constraint — if no node matches, the pod stays Pending indefinitely.

## nodeSelector vs nodeAffinity

```yaml
# Simple (hard constraint):
nodeSelector:
  disktype: ssd

# Flexible (required):
affinity:
  nodeAffinity:
    requiredDuringSchedulingIgnoredDuringExecution:
      nodeSelectorTerms:
      - matchExpressions:
        - key: disktype
          operator: In
          values: [ssd]

# Flexible (preferred, won't block):
affinity:
  nodeAffinity:
    preferredDuringSchedulingIgnoredDuringExecution:
    - weight: 1
      preference:
        matchExpressions:
        - key: disktype
          operator: In
          values: [ssd]
```

## Labeling Nodes

```bash
# Add label to node
kubectl label node <node-name> disktype=ssd

# Remove label
kubectl label node <node-name> disktype-

# Verify
kubectl get nodes --show-labels
kubectl get nodes -l disktype=ssd
```

## Interview Questions

**Q: "A pod is Pending with 'no nodes available to schedule pods'. How do you diagnose?"**
**A:** 1) `kubectl describe pod` → Events section. 2) Check nodeSelector/affinity. 3) Check taints with `kubectl describe node`. 4) Check resource availability with `kubectl describe node | grep -A5 Allocated`.

## Commands

```bash
kubectl get nodes --show-labels
kubectl describe pod -n k8squest -l app=web-app | grep -A10 Events
kubectl label node <node> disktype=ssd  # If you want to add the label instead
```
""")

level(W8,"level-72-resourcequota-exceeded",
"ResourceQuota Blocking Pod Creation",
"Namespace ResourceQuota for CPU is exhausted, new pods can't be created",
"Increase the ResourceQuota to allow the deployment to run",
250,"intermediate","15m",["ResourceQuota","namespace","resource-management"],
"""\
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: compute-quota
  namespace: k8squest
spec:
  hard:
    requests.cpu: "200m"     # ❌ Total namespace CPU too low
    requests.memory: "256Mi"
    limits.cpu: "400m"
    limits.memory: "512Mi"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: quota-test
  namespace: k8squest
spec:
  replicas: 3
  selector:
    matchLabels:
      app: quota-test
  template:
    metadata:
      labels:
        app: quota-test
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: "150m"    # 3 replicas × 150m = 450m > 200m quota
            memory: "64Mi"
          limits:
            cpu: "300m"
            memory: "128Mi"
""",
"""\
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: compute-quota
  namespace: k8squest
spec:
  hard:
    requests.cpu: "1"        # ✅ Enough for 3 × 150m = 450m
    requests.memory: "512Mi"
    limits.cpu: "2"
    limits.memory: "1Gi"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: quota-test
  namespace: k8squest
spec:
  replicas: 3
  selector:
    matchLabels:
      app: quota-test
  template:
    metadata:
      labels:
        app: quota-test
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: "150m"
            memory: "64Mi"
          limits:
            cpu: "300m"
            memory: "128Mi"
""",
"""\
#!/bin/bash
echo "Checking ResourceQuota and Deployment..."
READY=$(kubectl get deploy quota-test -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
QUOTA_CPU=$(kubectl get resourcequota compute-quota -n k8squest -o jsonpath='{.spec.hard.requests\.cpu}' 2>/dev/null)
if [[ "$READY" -ge 3 ]]; then
  echo "✅ All 3 pods running! Quota CPU=$QUOTA_CPU"
  exit 0
else
  echo "❌ Only $READY/3 pods ready. Quota may be too small."
  kubectl describe resourcequota compute-quota -n k8squest
  exit 1
fi
""",
"Your deployment only has 0-1 pods running despite requesting 3 replicas.",
"Run `kubectl describe resourcequota -n k8squest` to see used vs hard limits. Then check `kubectl get events -n k8squest | grep quota` for quota exceeded errors.",
"The ResourceQuota `requests.cpu: 200m` is too small for 3 pods × 150m = 450m total. Update the ResourceQuota to `requests.cpu: 1` and `limits.cpu: 2` to accommodate the workload.",
"""\
# 🎓 Mission Debrief: ResourceQuota Blocking Pod Creation

## What Happened
ResourceQuota enforces hard limits on total resource consumption in a namespace. When a new pod would exceed the quota, it's rejected with an error like: `exceeded quota: compute-quota, requested: requests.cpu=150m, used: requests.cpu=200m, limited: requests.cpu=200m`.

## ResourceQuota Fields

```yaml
spec:
  hard:
    # Compute resources
    requests.cpu: "4"
    requests.memory: "8Gi"
    limits.cpu: "8"
    limits.memory: "16Gi"

    # Object counts
    pods: "20"
    services: "10"
    persistentvolumeclaims: "5"
    secrets: "20"
    configmaps: "20"
```

## Checking Quota Usage

```bash
kubectl describe resourcequota -n k8squest
# Output:
# Name:            compute-quota
# Namespace:       k8squest
# Resource         Used   Hard
# --------         ----   ----
# limits.cpu       300m   400m    ← close to limit
# requests.cpu     150m   200m    ← close to limit
```

## Real-World Incident

A team had a namespace quota of `requests.cpu: 4`. During a traffic spike, HPA tried to scale from 5 to 12 pods (each needing 500m CPU = 6 CPU total). The scale-out failed silently — HPA kept trying, pods stayed at quota maximum, site was degraded for 20 minutes before ops noticed.

## Interview Questions

**Q: "How do you find which namespace is consuming the most resources?"**
**A:** `kubectl get resourcequota --all-namespaces` or `kubectl top pods --all-namespaces`.

**Q: "What happens when a pod creation is blocked by quota?"**
**A:** The ReplicaSet controller records an event: `Error creating: pods "x" is forbidden: exceeded quota`. The pod is never created. Check events with `kubectl get events -n <ns>`.

## Commands

```bash
kubectl describe resourcequota -n k8squest
kubectl get events -n k8squest --sort-by='.lastTimestamp'
kubectl top pods -n k8squest
```
""")

level(W8,"level-73-limitrange-default",
"Pod Rejected by LimitRange",
"Pod requests more memory than LimitRange maximum allows",
"Fix pod memory request to be within LimitRange bounds",
200,"intermediate","10m",["LimitRange","resourceLimits","namespacePolicy"],
"""\
---
apiVersion: v1
kind: LimitRange
metadata:
  name: mem-limit-range
  namespace: k8squest
spec:
  limits:
  - type: Container
    max:
      memory: "256Mi"
    min:
      memory: "64Mi"
    default:
      memory: "128Mi"
    defaultRequest:
      memory: "64Mi"
---
apiVersion: v1
kind: Pod
metadata:
  name: big-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    resources:
      requests:
        memory: "1Gi"    # ❌ Exceeds LimitRange max of 256Mi
      limits:
        memory: "2Gi"    # ❌ Exceeds LimitRange max of 256Mi
""",
"""\
---
apiVersion: v1
kind: LimitRange
metadata:
  name: mem-limit-range
  namespace: k8squest
spec:
  limits:
  - type: Container
    max:
      memory: "256Mi"
    min:
      memory: "64Mi"
    default:
      memory: "128Mi"
    defaultRequest:
      memory: "64Mi"
---
apiVersion: v1
kind: Pod
metadata:
  name: big-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    resources:
      requests:
        memory: "64Mi"   # ✅ Within LimitRange (64Mi–256Mi)
      limits:
        memory: "256Mi"  # ✅ At max allowed
""",
"""\
#!/bin/bash
echo "Checking pod and LimitRange..."
PHASE=$(kubectl get pod big-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
MEM=$(kubectl get pod big-pod -n k8squest -o jsonpath='{.spec.containers[0].resources.requests.memory}' 2>/dev/null)
if [[ "$PHASE" == "Running" ]]; then
  echo "✅ Pod Running with memory=$MEM"
  exit 0
else
  echo "❌ Pod phase=$PHASE memory=$MEM"
  kubectl describe pod big-pod -n k8squest | tail -15
  exit 1
fi
""",
"Pod creation is being rejected with a validation error mentioning LimitRange.",
"Run `kubectl describe limitrange -n k8squest` to see the max/min memory values. Then compare with what your pod is requesting.",
"The LimitRange sets max memory at 256Mi, but the pod requests 1Gi and limits to 2Gi — both exceed the max. Fix both `requests.memory` and `limits.memory` to be within the LimitRange bounds (64Mi to 256Mi).",
"""\
# 🎓 Mission Debrief: Pod Rejected by LimitRange

## What Happened
LimitRange policies are applied by an admission controller when pods are created. If a container's resources fall outside the allowed range, the pod is immediately rejected.

## LimitRange Fields

```yaml
spec:
  limits:
  - type: Container   # or Pod, PersistentVolumeClaim
    max:
      cpu: "2"
      memory: "1Gi"    # Container cannot exceed this
    min:
      cpu: "100m"
      memory: "64Mi"   # Container must request at least this
    default:           # Applied when limit is not specified
      cpu: "500m"
      memory: "256Mi"
    defaultRequest:    # Applied when request is not specified
      cpu: "100m"
      memory: "128Mi"
    maxLimitRequestRatio:
      cpu: "4"         # limit cannot be > 4x the request
```

## LimitRange vs ResourceQuota

| Feature | LimitRange | ResourceQuota |
|---------|-----------|---------------|
| Scope | Per container/pod | Entire namespace |
| Enforces | Min/max per resource | Total namespace usage |
| Sets defaults | Yes | No |

## Interview Questions

**Q: "Why would you set a LimitRange in a namespace?"**
**A:** To prevent single pods from consuming all cluster resources, to ensure all pods have resource limits (required for HPA), and to set reasonable defaults so developers don't need to specify resources every time.

## Commands

```bash
kubectl describe limitrange -n k8squest
kubectl get limitrange -n k8squest -o yaml
```
""")

level(W8,"level-74-namespace-psa-violation",
"Pod Blocked by Pod Security Admission",
"Namespace enforces 'restricted' PSA policy but pod runs as root",
"Fix pod security context to comply with restricted policy",
300,"advanced","20m",["PodSecurityAdmission","PSA","securityContext","restricted"],
"""\
---
apiVersion: v1
kind: Namespace
metadata:
  name: k8squest
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/enforce-version: latest
---
apiVersion: v1
kind: Pod
metadata:
  name: psa-test
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    # ❌ No securityContext — violates restricted policy
    # restricted requires: runAsNonRoot, readOnlyRootFilesystem,
    # allowPrivilegeEscalation: false, seccompProfile
    resources:
      requests:
        cpu: "50m"
        memory: "64Mi"
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: psa-test
  namespace: k8squest
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    seccompProfile:
      type: RuntimeDefault   # ✅ Required by restricted policy
  containers:
  - name: app
    image: nginx:1.25
    securityContext:
      allowPrivilegeEscalation: false   # ✅ Required
      readOnlyRootFilesystem: true       # ✅ Required
      capabilities:
        drop: ["ALL"]                    # ✅ Required
    volumeMounts:
    - name: tmp
      mountPath: /tmp
    - name: cache
      mountPath: /var/cache/nginx
    - name: run
      mountPath: /var/run
    resources:
      requests:
        cpu: "50m"
        memory: "64Mi"
  volumes:
  - name: tmp
    emptyDir: {}
  - name: cache
    emptyDir: {}
  - name: run
    emptyDir: {}
""",
"""\
#!/bin/bash
echo "Checking PSA compliance..."
PHASE=$(kubectl get pod psa-test -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
NONROOT=$(kubectl get pod psa-test -n k8squest -o jsonpath='{.spec.securityContext.runAsNonRoot}' 2>/dev/null)
if [[ "$PHASE" == "Running" && "$NONROOT" == "true" ]]; then
  echo "✅ Pod is Running and complies with restricted PSA policy"
  exit 0
else
  echo "❌ Pod phase=$PHASE runAsNonRoot=$NONROOT"
  kubectl describe pod psa-test -n k8squest | tail -15
  exit 1
fi
""",
"Pod creation is being rejected with a policy violation warning about security standards.",
"Run `kubectl get namespace k8squest --show-labels` to see the PSA enforcement level. Then read about what 'restricted' policy requires: non-root user, read-only filesystem, no privilege escalation, seccomp profile.",
"The namespace enforces `restricted` PSA. Add to the pod: `securityContext.runAsNonRoot: true`, `securityContext.seccompProfile.type: RuntimeDefault`, and to each container: `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: [ALL]`.",
"""\
# 🎓 Mission Debrief: Pod Blocked by Pod Security Admission

## What Happened
Pod Security Admission (PSA) replaced PodSecurityPolicy in Kubernetes 1.25+. It enforces security standards at the namespace level via labels.

## PSA Policy Levels

| Level | Restrictions |
|-------|-------------|
| `privileged` | No restrictions (for system namespaces) |
| `baseline` | Prevents known privilege escalations |
| `restricted` | Heavily restricted, current best practices |

## Restricted Policy Requirements

```yaml
# Pod-level:
securityContext:
  runAsNonRoot: true
  seccompProfile:
    type: RuntimeDefault  # or Localhost

# Container-level:
securityContext:
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true
  capabilities:
    drop: ["ALL"]
```

## PSA Modes

```yaml
labels:
  pod-security.kubernetes.io/enforce: restricted   # Reject violations
  pod-security.kubernetes.io/audit: restricted      # Log violations
  pod-security.kubernetes.io/warn: restricted       # Warn users
```

## Real-World Impact

CKS exam heavily tests PSA. Know all three levels and what each requires.

## Commands

```bash
kubectl get namespace k8squest --show-labels
kubectl label namespace k8squest pod-security.kubernetes.io/enforce=restricted
kubectl run test --image=nginx -n k8squest --dry-run=server  # Preview rejection
```
""")

level(W8,"level-75-pdb-drain",
"PDB Blocks Node Drain",
"PodDisruptionBudget minAvailable equals replica count, making node drain impossible",
"Fix PDB minAvailable to allow at least one pod disruption",
300,"advanced","15m",["PodDisruptionBudget","PDB","node-drain","maintenance"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: critical-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: critical-app
  template:
    metadata:
      labels:
        app: critical-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: critical-app-pdb
  namespace: k8squest
spec:
  minAvailable: 2   # ❌ Equals replica count — drain is impossible!
  selector:
    matchLabels:
      app: critical-app
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: critical-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: critical-app
  template:
    metadata:
      labels:
        app: critical-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: critical-app-pdb
  namespace: k8squest
spec:
  minAvailable: 1   # ✅ Allows 1 pod to be disrupted during drain
  selector:
    matchLabels:
      app: critical-app
""",
"""\
#!/bin/bash
echo "Checking PDB disruptions allowed..."
ALLOWED=$(kubectl get pdb critical-app-pdb -n k8squest -o jsonpath='{.status.disruptionsAllowed}' 2>/dev/null)
MIN=$(kubectl get pdb critical-app-pdb -n k8squest -o jsonpath='{.spec.minAvailable}' 2>/dev/null)
if [[ "$ALLOWED" -ge 1 ]]; then
  echo "✅ PDB allows $ALLOWED disruption(s). minAvailable=$MIN"
  exit 0
else
  echo "❌ PDB disruptionsAllowed=$ALLOWED (need >= 1 for drain)"
  kubectl get pdb -n k8squest
  exit 1
fi
""",
"When you try to drain a node, it hangs forever with 'Cannot evict pod as it would violate the pod's disruption budget'.",
"Run `kubectl get pdb -n k8squest` and look at the ALLOWED column. Also check: if minAvailable equals the total replicas, is it ever possible to disrupt any pod?",
"With 2 replicas and `minAvailable: 2`, Kubernetes cannot evict any pod without dropping below the minimum. Change `minAvailable: 1` — this means 1 pod must always be available, so 1 can be disrupted (enough for a rolling drain).",
"""\
# 🎓 Mission Debrief: PDB Blocks Node Drain

## What Happened
A PodDisruptionBudget with `minAvailable` equal to the replica count creates a mathematical impossibility: you can never disrupt any pod without violating the budget.

## PDB Math

```
replicas: 2, minAvailable: 2
disruptionsAllowed = replicas - minAvailable = 2 - 2 = 0
Result: NO disruptions possible → node drain hangs forever
```

```
replicas: 2, minAvailable: 1
disruptionsAllowed = 2 - 1 = 1
Result: 1 pod can be disrupted → drain proceeds
```

## minAvailable vs maxUnavailable

```yaml
# Keep at least 80% available:
spec:
  minAvailable: "80%"

# Allow up to 20% unavailable:
spec:
  maxUnavailable: "20%"

# Keep at least 2 pods:
spec:
  minAvailable: 2
```

## Node Drain Flow

```
kubectl drain <node>
  → For each pod: Try to evict
  → Check PDB: disruptionsAllowed > 0?
    → Yes: Evict pod, decrement disruptionsAllowed
    → No: Block, keep retrying
```

## Real-World Scenario

DevOps team scheduled maintenance at 2am. Node drain hung for 45 minutes until they force-deleted pods (risky). Root cause: PDB set by a developer who wanted "always all replicas running" without understanding drain implications.

## Interview Questions

**Q: "How do you perform zero-downtime node maintenance?"**
**A:** 1) `kubectl cordon <node>` (stop new pods), 2) `kubectl drain <node> --ignore-daemonsets` (evict existing pods respecting PDB), 3) Perform maintenance, 4) `kubectl uncordon <node>`.

## Commands

```bash
kubectl get pdb -n k8squest
kubectl describe pdb critical-app-pdb -n k8squest
# Simulate drain (dry-run):
kubectl drain <node> --dry-run --ignore-daemonsets
```
""")

level(W8,"level-76-taint-effect-mismatch",
"Toleration Effect Mismatch",
"Pod has toleration for NoSchedule but node taint is NoExecute — pod gets evicted",
"Fix the toleration effect to match the node's NoExecute taint",
250,"intermediate","12m",["tolerations","taints","NoExecute","NoSchedule"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: tolerant-pod
  namespace: k8squest
spec:
  tolerations:
  - key: "dedicated"
    operator: "Equal"
    value: "gpu"
    effect: "NoSchedule"   # ❌ Node has NoExecute taint, not NoSchedule
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh","-c","sleep 3600"]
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
  name: tolerant-pod
  namespace: k8squest
spec:
  tolerations:
  - key: "dedicated"
    operator: "Equal"
    value: "gpu"
    effect: "NoExecute"   # ✅ Matches the NoExecute taint on the node
  # Also keep NoSchedule toleration for scheduling
  - key: "dedicated"
    operator: "Equal"
    value: "gpu"
    effect: "NoSchedule"
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh","-c","sleep 3600"]
    resources:
      requests:
        cpu: "10m"
        memory: "16Mi"
""",
"""\
#!/bin/bash
echo "Checking pod tolerations..."
EFFECTS=$(kubectl get pod tolerant-pod -n k8squest -o jsonpath='{.spec.tolerations[*].effect}' 2>/dev/null)
PHASE=$(kubectl get pod tolerant-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if echo "$EFFECTS" | grep -q "NoExecute"; then
  echo "✅ Pod has NoExecute toleration. Phase=$PHASE Effects=$EFFECTS"
  exit 0
else
  echo "❌ No NoExecute toleration found. Effects=$EFFECTS Phase=$PHASE"
  exit 1
fi
""",
"Your pod keeps getting evicted shortly after being scheduled. It goes Running then gets terminated.",
"Run `kubectl describe node <node-name>` and look at the Taints section. What effect does the taint have? Then check your pod's tolerations with `kubectl describe pod tolerant-pod -n k8squest`.",
"The node has a `NoExecute` taint but your pod only tolerates `NoSchedule`. NoSchedule prevents scheduling but doesn't evict running pods. NoExecute both prevents scheduling AND evicts running pods that don't tolerate it. Add `effect: NoExecute` to your tolerations.",
"""\
# 🎓 Mission Debrief: Toleration Effect Mismatch

## What Happened
Three taint effects have different behaviors:

| Effect | New pods? | Existing pods? |
|--------|-----------|---------------|
| NoSchedule | ❌ Blocked | ✅ Stay running |
| PreferNoSchedule | Avoid if possible | ✅ Stay running |
| NoExecute | ❌ Blocked | ❌ **Evicted** unless tolerated |

Your pod tolerated `NoSchedule` so it was scheduled. But `NoExecute` taint evicted it after scheduling.

## Toleration Matching Rules

A toleration matches a taint if:
1. Keys match (or toleration key is empty = matches all)
2. Effects match (or toleration effect is empty = matches all effects)
3. If operator=Equal: values must match
4. If operator=Exists: value field ignored

## Tolerate All Taints (Emergency)

```yaml
tolerations:
- operator: "Exists"  # Matches any key/value/effect
```

Use only for debugging — too permissive for production.

## toleration with tolerationSeconds

```yaml
tolerations:
- key: "node.kubernetes.io/not-ready"
  operator: "Exists"
  effect: "NoExecute"
  tolerationSeconds: 300  # Stay for 5 min, then evict
```

Kubernetes adds this automatically for `not-ready` and `unreachable` nodes.

## Commands

```bash
kubectl describe node <node> | grep -A5 Taints
kubectl describe pod tolerant-pod -n k8squest | grep -A10 Tolerations
kubectl taint node <node> dedicated=gpu:NoExecute  # Add taint (for testing)
kubectl taint node <node> dedicated=gpu:NoExecute- # Remove taint
```
""")

level(W8,"level-77-sa-missing",
"Pod ServiceAccount Not Found",
"Pod references a ServiceAccount that doesn't exist in the namespace",
"Create the missing ServiceAccount so the pod can start",
150,"beginner","8m",["ServiceAccount","RBAC","pod-identity"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  serviceAccountName: app-service-account   # ❌ SA doesn't exist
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
# ✅ Create the ServiceAccount first
apiVersion: v1
kind: ServiceAccount
metadata:
  name: app-service-account
  namespace: k8squest
  annotations:
    description: "Service account for app-pod"
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  serviceAccountName: app-service-account   # ✅ Now references existing SA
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
echo "Checking ServiceAccount and Pod..."
SA=$(kubectl get sa app-service-account -n k8squest -o jsonpath='{.metadata.name}' 2>/dev/null)
PHASE=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [[ "$SA" == "app-service-account" && "$PHASE" == "Running" ]]; then
  echo "✅ SA exists and pod is Running!"
  exit 0
else
  echo "❌ SA=$SA Phase=$PHASE"
  exit 1
fi
""",
"Your pod can't be created and you see an error about a service account.",
"Try applying the pod YAML and read the error message carefully. Then run `kubectl get serviceaccount -n k8squest` to see which service accounts exist.",
"The pod references `serviceAccountName: app-service-account` but that SA doesn't exist. Create it first: `kubectl create serviceaccount app-service-account -n k8squest`, then apply the pod.",
"""\
# 🎓 Mission Debrief: Pod ServiceAccount Not Found

## What Happened
Every pod runs as a ServiceAccount identity. If the specified SA doesn't exist, the pod can't be created.

## ServiceAccount Basics

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: my-sa
  namespace: my-ns
automountServiceAccountToken: true  # default
```

**Default behavior:** If no `serviceAccountName` is set, the pod uses the `default` SA in its namespace.

## What ServiceAccounts Provide

1. **Identity** for the pod when calling the Kubernetes API
2. **Token** auto-mounted at `/var/run/secrets/kubernetes.io/serviceaccount/token`
3. **RBAC binding point** — attach Roles/ClusterRoles to the SA

## Minimal ServiceAccount Pattern (Security Best Practice)

```yaml
# SA with token automount disabled:
apiVersion: v1
kind: ServiceAccount
metadata:
  name: no-api-access
automountServiceAccountToken: false

# Re-enable per-pod if needed:
spec:
  automountServiceAccountToken: true
```

## Interview Questions

**Q: "Should every pod use its own ServiceAccount?"**
**A:** Security best practice: yes. Each workload should have a dedicated SA with minimal RBAC permissions. Sharing SAs across workloads violates least-privilege.

## Commands

```bash
kubectl get serviceaccount -n k8squest
kubectl create serviceaccount app-sa -n k8squest
kubectl describe pod app-pod -n k8squest | grep Service
```
""")

level(W8,"level-78-configmap-envfrom",
"Deployment Fails — Missing ConfigMap",
"Deployment uses envFrom to load ConfigMap that doesn't exist",
"Create the missing ConfigMap with required configuration data",
150,"beginner","10m",["ConfigMap","envFrom","environment-variables"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: config-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: config-app
  template:
    metadata:
      labels:
        app: config-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        envFrom:
        - configMapRef:
            name: app-config   # ❌ ConfigMap 'app-config' doesn't exist
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
---
# ✅ Create the ConfigMap first
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
  namespace: k8squest
data:
  APP_ENV: "production"
  LOG_LEVEL: "info"
  MAX_CONNECTIONS: "100"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: config-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: config-app
  template:
    metadata:
      labels:
        app: config-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        envFrom:
        - configMapRef:
            name: app-config   # ✅ ConfigMap now exists
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "Checking ConfigMap and Deployment..."
CM=$(kubectl get configmap app-config -n k8squest -o jsonpath='{.metadata.name}' 2>/dev/null)
READY=$(kubectl get deploy config-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ "$CM" == "app-config" && "$READY" -ge 1 ]]; then
  echo "✅ ConfigMap exists and deployment has $READY ready pod(s)!"
  exit 0
else
  echo "❌ ConfigMap=$CM DeploymentReady=$READY"
  exit 1
fi
""",
"Your deployment's pod keeps failing to start. The pod shows CreateContainerConfigError.",
"Run `kubectl describe pod -n k8squest -l app=config-app` and look at the Events section. It should tell you which ConfigMap is missing.",
"The pod fails because `envFrom: configMapRef: app-config` references a ConfigMap that doesn't exist. Create it: `kubectl create configmap app-config --from-literal=APP_ENV=production -n k8squest`.",
"""\
# 🎓 Mission Debrief: Deployment Fails — Missing ConfigMap

## What Happened
`envFrom.configMapRef` loads ALL keys from a ConfigMap as environment variables. If the ConfigMap doesn't exist, the container fails to start with `CreateContainerConfigError`.

## envFrom vs env

```yaml
# Load ALL keys from ConfigMap:
envFrom:
- configMapRef:
    name: app-config   # APP_ENV, LOG_LEVEL, etc. all become env vars
    optional: false    # default = fail if missing; true = skip if missing

# Load specific keys:
env:
- name: LOG_LEVEL
  valueFrom:
    configMapKeyRef:
      name: app-config
      key: LOG_LEVEL
      optional: true   # Don't fail if key missing
```

## Making References Optional

```yaml
envFrom:
- configMapRef:
    name: app-config
    optional: true  # Pod starts even if ConfigMap missing
```

Use `optional: true` when the config is truly optional. Most production configs should be `optional: false` (default) to fail fast.

## ConfigMap vs Secret

| Use ConfigMap for | Use Secret for |
|-------------------|---------------|
| App config, feature flags | Passwords, API keys |
| Non-sensitive settings | TLS certificates |
| Database hostnames | Private keys |

## Commands

```bash
kubectl create configmap app-config --from-literal=APP_ENV=prod -n k8squest
kubectl get configmap app-config -n k8squest -o yaml
kubectl exec -n k8squest <pod> -- env | grep APP_ENV
```
""")

level(W8,"level-79-secret-volume-missing",
"Secret Volume Mount Fails",
"Deployment mounts a Secret as volume but the Secret doesn't exist",
"Create the missing Secret so the deployment can mount it",
150,"beginner","10m",["Secret","volumes","volumeMounts"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: secure-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: secure-app
  template:
    metadata:
      labels:
        app: secure-app
    spec:
      volumes:
      - name: app-secrets
        secret:
          secretName: app-credentials   # ❌ Secret doesn't exist
      containers:
      - name: app
        image: nginx:1.25
        volumeMounts:
        - name: app-secrets
          mountPath: /etc/secrets
          readOnly: true
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
---
# ✅ Create the Secret first
apiVersion: v1
kind: Secret
metadata:
  name: app-credentials
  namespace: k8squest
type: Opaque
data:
  db-password: cGFzc3dvcmQxMjM=   # base64: password123
  api-key: c2VjcmV0LWFwaS1rZXk=   # base64: secret-api-key
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: secure-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: secure-app
  template:
    metadata:
      labels:
        app: secure-app
    spec:
      volumes:
      - name: app-secrets
        secret:
          secretName: app-credentials   # ✅ Secret now exists
      containers:
      - name: app
        image: nginx:1.25
        volumeMounts:
        - name: app-secrets
          mountPath: /etc/secrets
          readOnly: true
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "Checking Secret and Deployment..."
SECRET=$(kubectl get secret app-credentials -n k8squest -o jsonpath='{.type}' 2>/dev/null)
READY=$(kubectl get deploy secure-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ -n "$SECRET" && "$READY" -ge 1 ]]; then
  echo "✅ Secret type=$SECRET, Deployment ready=$READY"
  exit 0
else
  echo "❌ Secret=$SECRET DeploymentReady=$READY"
  exit 1
fi
""",
"Your secure app pods show CreateContainerConfigError. The app needs secret credentials mounted as files.",
"Run `kubectl describe pod -n k8squest -l app=secure-app`. The events will show exactly which Secret is missing.",
"Create the missing Secret: `kubectl create secret generic app-credentials --from-literal=db-password=password123 --from-literal=api-key=secret-key -n k8squest`. Then re-apply the deployment.",
"""\
# 🎓 Mission Debrief: Secret Volume Mount Fails

## What Happened
When a pod references a Secret as a volume and the Secret doesn't exist, the pod fails with `MountVolume.SetUp failed`.

## Secret as Volume vs EnvVar

```yaml
# As volume files (preferred for certs and multi-line secrets):
volumes:
- name: creds
  secret:
    secretName: app-credentials
    defaultMode: 0400  # Read-only for owner
containers:
- volumeMounts:
  - name: creds
    mountPath: /etc/secrets
# Result: /etc/secrets/db-password and /etc/secrets/api-key as files

# As environment variables (simple key-value):
env:
- name: DB_PASSWORD
  valueFrom:
    secretKeyRef:
      name: app-credentials
      key: db-password
```

## Prefer Files Over EnvVars for Secrets

Environment variables are:
- Visible in `kubectl describe pod`
- Often logged by apps accidentally
- Inherited by child processes

Files mounted from Secrets are:
- Only readable by processes that explicitly open the file
- Can be updated without pod restart (after ~60s sync)
- Better audited

## Creating Secrets

```bash
# From literals
kubectl create secret generic my-secret \
  --from-literal=password=secret123

# From files
kubectl create secret generic tls-certs \
  --from-file=tls.crt=./cert.pem \
  --from-file=tls.key=./key.pem
```

## Commands

```bash
kubectl get secrets -n k8squest
kubectl describe secret app-credentials -n k8squest
kubectl get pod -n k8squest -l app=secure-app -o yaml | grep -A10 volumes
```
""")

level(W8,"level-80-wrong-scheduler",
"Pod Requesting Non-Existent Scheduler",
"Pod specifies custom schedulerName that doesn't exist — pod stays Pending",
"Remove custom schedulerName to use the default scheduler",
200,"intermediate","10m",["scheduler","schedulerName","pod-scheduling"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: custom-scheduled-pod
  namespace: k8squest
spec:
  schedulerName: my-custom-scheduler   # ❌ This scheduler doesn't exist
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
apiVersion: v1
kind: Pod
metadata:
  name: custom-scheduled-pod
  namespace: k8squest
spec:
  schedulerName: default-scheduler   # ✅ Use the built-in default scheduler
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
echo "Checking pod scheduler..."
SCHED=$(kubectl get pod custom-scheduled-pod -n k8squest -o jsonpath='{.spec.schedulerName}' 2>/dev/null)
PHASE=$(kubectl get pod custom-scheduled-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [[ "$PHASE" == "Running" ]]; then
  echo "✅ Pod Running with scheduler=$SCHED"
  exit 0
else
  echo "❌ Pod phase=$PHASE scheduler=$SCHED"
  kubectl describe pod custom-scheduled-pod -n k8squest | tail -10
  exit 1
fi
""",
"Your pod stays in Pending state indefinitely. Resources are available on the cluster.",
"Run `kubectl describe pod custom-scheduled-pod -n k8squest`. Look at the `Scheduler` field and the Events. If no scheduler picks it up, the pod will wait forever.",
"The pod has `schedulerName: my-custom-scheduler` — a scheduler that doesn't exist. Only the `default-scheduler` is running. Change to `schedulerName: default-scheduler` or remove the field entirely (defaults to `default-scheduler`).",
"""\
# 🎓 Mission Debrief: Pod Requesting Non-Existent Scheduler

## What Happened
Each pod is assigned to a scheduler by name. The default scheduler is `default-scheduler`. If you specify a `schedulerName` that no running scheduler watches for, the pod is simply ignored — it stays in Pending with no events.

## Custom Schedulers

Kubernetes supports multiple schedulers running simultaneously. Each scheduler watches for pods with a specific `schedulerName`:

```yaml
# Pod for custom scheduler:
spec:
  schedulerName: gpu-scheduler

# The custom scheduler deployment watches for this name
```

## When You Need Custom Schedulers

- GPU workloads requiring special placement logic
- Batch systems with bin-packing optimization
- Topology-aware placement beyond built-in support
- Priority-aware placement for financial workloads

## Scheduler Profiles (k8s 1.18+)

Multiple scheduling profiles in ONE scheduler:
```yaml
# kube-scheduler config
profiles:
- schedulerName: default-scheduler
  plugins: ...
- schedulerName: high-throughput-scheduler
  plugins: ...
```

## Debugging Pending Pods

```
kubectl describe pod <name> → Events section
No events → no scheduler picked it up (wrong schedulerName)
"Insufficient cpu" → resource constraints
"node(s) didn't match node selector" → nodeSelector/affinity issue
"0/3 nodes are available" → could be anything above
```

## Commands

```bash
kubectl get pod custom-scheduled-pod -n k8squest -o yaml | grep scheduler
kubectl describe pod custom-scheduled-pod -n k8squest | grep -A5 Events
```
""")

print("\n=== World 9: Observability & Troubleshooting ===")
W9 = "world-9-observability"

level(W9,"level-81-startup-probe-missing",
"Slow App Killed Before Ready",
"Liveness probe kills slow-starting app before startup completes — no startupProbe defined",
"Add startupProbe to give the application enough time to initialize",
250,"intermediate","15m",["startupProbe","livenessProbe","slow-start"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: slow-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: slow-app
  template:
    metadata:
      labels:
        app: slow-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        # ❌ livenessProbe fires too fast for slow-starting apps
        livenessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 5
          periodSeconds: 5
          failureThreshold: 3   # Kills after 5 + 3×5 = 20s → too short!
        # ❌ No startupProbe — app needs 60s to initialize in production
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
  name: slow-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: slow-app
  template:
    metadata:
      labels:
        app: slow-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        # ✅ startupProbe gives the app time to initialize
        startupProbe:
          httpGet:
            path: /
            port: 80
          failureThreshold: 30   # 30 × 10s = 300s max startup time
          periodSeconds: 10
        # ✅ livenessProbe only kicks in AFTER startupProbe succeeds
        livenessProbe:
          httpGet:
            path: /
            port: 80
          periodSeconds: 15
          failureThreshold: 3
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "Checking deployment probes..."
HAS_STARTUP=$(kubectl get deploy slow-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].startupProbe}' 2>/dev/null)
READY=$(kubectl get deploy slow-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ -n "$HAS_STARTUP" && "$READY" -ge 1 ]]; then
  echo "✅ startupProbe configured and deployment is ready!"
  exit 0
else
  echo "❌ startupProbe=$HAS_STARTUP readyReplicas=$READY"
  exit 1
fi
""",
"Your deployment pods keep restarting. They briefly become Running then get killed and restart.",
"Run `kubectl describe pod -n k8squest -l app=slow-app` and look at the restart count and Events. What reason does Kubernetes give for killing the container? Is there a startup probe configured?",
"The liveness probe is killing the pod before it finishes starting. Add a `startupProbe` with `failureThreshold: 30` and `periodSeconds: 10` — this gives 300 seconds for startup. The liveness probe won't fire until the startup probe succeeds.",
"""\
# 🎓 Mission Debrief: Slow App Killed Before Ready

## What Happened
Without a `startupProbe`, the `livenessProbe` starts checking immediately after `initialDelaySeconds`. For slow-starting apps (JVM warmup, database migration, etc.), the liveness probe times out before the app is ready and kills the container → CrashLoopBackOff.

## Three Probe Types

```
Container starts
    │
    ├── startupProbe: Is app started? (fires repeatedly until success or timeout)
    │        ↓ succeeds
    ├── readinessProbe: Is app ready for traffic? (continuous, affects Service endpoints)
    └── livenessProbe: Is app alive? (continuous, kills if fails)
```

## startupProbe Configuration

```yaml
startupProbe:
  httpGet:
    path: /healthz
    port: 8080
  failureThreshold: 30   # Max 30 failures
  periodSeconds: 10      # Check every 10s
  # Total allowed startup time = 30 × 10 = 300 seconds
```

While startupProbe is failing: liveness and readiness probes are **disabled**.
Once startupProbe succeeds: it **stops** running, liveness/readiness take over.

## Real-World Scenario

Spring Boot application with database migration on startup. Normal startup: 45s. Under load: up to 90s. Without startupProbe, liveness probe (initialDelay: 30s, failureThreshold: 3, period: 10s = max 60s) killed it during migration. Added startupProbe with 15×20s = 300s budget.

## Interview Questions

**Q: "What's the difference between startupProbe and initialDelaySeconds?"**
**A:** initialDelaySeconds delays the first probe check but the timeout is fixed. startupProbe is flexible — it keeps retrying until `failureThreshold × periodSeconds` elapses, giving slow apps a dynamic window.

**Q: "When would readiness fail but liveness succeed?"**
**A:** App is running but temporarily overloaded (too many requests). It should stop receiving traffic (readiness fails) but shouldn't be killed (liveness succeeds).

## Commands

```bash
kubectl describe pod -n k8squest -l app=slow-app | grep -E "Restart|Liveness|Startup"
kubectl get pod -n k8squest -l app=slow-app -o wide
```
""")

level(W9,"level-82-liveness-wrong-path",
"Liveness Probe Wrong HTTP Path",
"Liveness probe checks /healthz-wrong, app only exposes /health — pod restarts repeatedly",
"Fix the liveness probe HTTP path to match the app's actual health endpoint",
200,"intermediate","10m",["livenessProbe","httpGet","health-check"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: health-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: health-app
  template:
    metadata:
      labels:
        app: health-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        livenessProbe:
          httpGet:
            path: /healthz-does-not-exist   # ❌ Wrong path — nginx returns 404
            port: 80
          initialDelaySeconds: 5
          periodSeconds: 10
          failureThreshold: 3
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
  name: health-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: health-app
  template:
    metadata:
      labels:
        app: health-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        livenessProbe:
          httpGet:
            path: /   # ✅ nginx returns 200 on root path
            port: 80
          initialDelaySeconds: 5
          periodSeconds: 10
          failureThreshold: 3
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "Checking liveness probe path..."
PATH_VAL=$(kubectl get deploy health-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].livenessProbe.httpGet.path}' 2>/dev/null)
RESTARTS=$(kubectl get pod -n k8squest -l app=health-app -o jsonpath='{.items[0].status.containerStatuses[0].restartCount}' 2>/dev/null)
READY=$(kubectl get deploy health-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ "$PATH_VAL" != *"does-not-exist"* && "$READY" -ge 1 ]]; then
  echo "✅ Liveness probe path=$PATH_VAL, deployment ready, restarts=$RESTARTS"
  exit 0
else
  echo "❌ Liveness probe path=$PATH_VAL ready=$READY restarts=$RESTARTS"
  exit 1
fi
""",
"Your nginx pods keep restarting every 30 seconds. The app runs fine, but Kubernetes keeps killing it.",
"Check restart count with `kubectl get pods -n k8squest`. Then: `kubectl describe pod -n k8squest -l app=health-app | grep -A5 Liveness`. What path is the probe checking?",
"The liveness probe is checking `/healthz-does-not-exist` which nginx doesn't serve — it returns 404. A non-2xx response is treated as failure. Change the path to `/` which nginx serves with 200 OK.",
"""\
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
""")

level(W9,"level-83-readiness-wrong-port",
"Readiness Probe Wrong Port — Pod Never Gets Traffic",
"Readiness probe checks port 9090 but app listens on 8080 — pod always NotReady",
"Fix readiness probe port to match the application port",
200,"intermediate","10m",["readinessProbe","port","service-traffic"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ready-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: ready-app
  template:
    metadata:
      labels:
        app: ready-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        ports:
        - containerPort: 80
        readinessProbe:
          httpGet:
            path: /
            port: 9090   # ❌ nginx listens on 80, not 9090 → Connection refused
          initialDelaySeconds: 3
          periodSeconds: 5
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
  name: ready-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: ready-app
  template:
    metadata:
      labels:
        app: ready-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        ports:
        - containerPort: 80
        readinessProbe:
          httpGet:
            path: /
            port: 80   # ✅ Matches nginx container port
          initialDelaySeconds: 3
          periodSeconds: 5
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "Checking readiness probe port..."
RPORT=$(kubectl get deploy ready-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].readinessProbe.httpGet.port}' 2>/dev/null)
READY=$(kubectl get deploy ready-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ "$RPORT" == "80" && "$READY" -ge 2 ]]; then
  echo "✅ Readiness probe port=$RPORT, $READY pods ready!"
  exit 0
else
  echo "❌ Readiness probe port=$RPORT, readyReplicas=$READY"
  exit 1
fi
""",
"Your pods show Running but the READY column shows 0/1. No traffic is reaching the pods.",
"Run `kubectl get pods -n k8squest -l app=ready-app` and look at the READY column. Then: `kubectl describe pod -n k8squest -l app=ready-app | grep -A5 Readiness`.",
"The readiness probe checks port 9090 but nginx only listens on port 80. Change `readinessProbe.httpGet.port` from `9090` to `80`.",
"""\
# 🎓 Mission Debrief: Readiness Probe Wrong Port

## What Happened
Pods show `Running` (container started) but `0/1` in READY column (readiness probe failing). A pod not Ready is removed from Service endpoints — no traffic is sent to it.

## Pod Lifecycle + Traffic

```
Container Running → startupProbe passes → readinessProbe passes → Added to Service endpoints
                                        → readinessProbe fails → Removed from endpoints (no traffic)
                    → livenessProbe fails → Container killed and restarted
```

## Checking Readiness

```bash
kubectl get pods -n k8squest
# NAME          READY   STATUS    RESTARTS
# ready-app-x   0/1     Running   0   ← Running but NOT ready
# ready-app-y   1/1     Running   0   ← Running AND ready

kubectl get endpoints ready-service -n k8squest
# Only Ready pods appear here
```

## When Readiness Probe Fails

- Pod stays in Running state (not killed)
- Pod is removed from Service endpoints
- Traffic stops going to that pod
- Pod is re-added when probe passes again

This is useful for:
- Draining connections during shutdown (`preStop` hook + sleep)
- Temporarily overloaded pods
- Configuration reload

## Interview Questions

**Q: "Pod is Running but getting no traffic. How do you debug?"**
**A:** 1) Check READY column: `kubectl get pods`. 2) If 0/1, check readiness probe: `kubectl describe pod`. 3) Check endpoints: `kubectl get endpoints <service>`. 4) Fix probe configuration.

## Commands

```bash
kubectl get pods -n k8squest -l app=ready-app
kubectl get endpoints -n k8squest
kubectl describe pod -n k8squest -l app=ready-app | grep -A8 Readiness
```
""")

level(W9,"level-84-oomkilled",
"Container OOMKilled — Memory Limit Too Low",
"Container gets killed by OOMKiller because memory limit is set too low",
"Increase memory limit to prevent OOMKilled restarts",
200,"intermediate","10m",["OOMKilled","memoryLimit","resources","containerResources"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: memory-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: memory-app
  template:
    metadata:
      labels:
        app: memory-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            memory: "4Mi"
            cpu: "10m"
          limits:
            memory: "8Mi"    # ❌ Far too low for nginx — will OOMKill
            cpu: "100m"
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: memory-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: memory-app
  template:
    metadata:
      labels:
        app: memory-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            memory: "64Mi"    # ✅ Reasonable for nginx
            cpu: "50m"
          limits:
            memory: "128Mi"   # ✅ Allows nginx to operate normally
            cpu: "200m"
""",
"""\
#!/bin/bash
echo "Checking memory limits..."
MEM_LIMIT=$(kubectl get deploy memory-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.limits.memory}' 2>/dev/null)
READY=$(kubectl get deploy memory-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ "$READY" -ge 1 ]]; then
  echo "✅ Deployment ready with memory limit=$MEM_LIMIT"
  exit 0
else
  REASON=$(kubectl get pod -n k8squest -l app=memory-app -o jsonpath='{.items[0].status.containerStatuses[0].lastState.terminated.reason}' 2>/dev/null)
  echo "❌ Deployment not ready. Last termination reason=$REASON"
  exit 1
fi
""",
"Your pod keeps restarting. It runs briefly then dies. Check the restart reason.",
"Run `kubectl describe pod -n k8squest -l app=memory-app` and look for `OOMKilled` in the Last State section. Also check `kubectl get pod -n k8squest -l app=memory-app`.",
"The container is being killed because it exceeds the memory limit of 8Mi. nginx needs at least 32-64Mi. Increase `limits.memory` to `128Mi` and `requests.memory` to `64Mi`.",
"""\
# 🎓 Mission Debrief: Container OOMKilled

## What Happened
When a container's memory usage exceeds its `limits.memory`, the Linux kernel's OOM Killer terminates the process. Kubernetes records this as `OOMKilled`.

## Diagnosing OOMKilled

```bash
kubectl describe pod <pod> -n k8squest
# Look for:
# Last State:     Terminated
#   Reason:       OOMKilled
#   Exit Code:    137   ← 137 = SIGKILL (128 + 9)

# Or:
kubectl get pod <pod> -n k8squest -o yaml | grep -A5 lastState
```

## Memory Limit vs Request

```
requests.memory → Used for scheduling (guaranteed)
limits.memory   → Hard ceiling (OOMKill if exceeded)

If limits > requests:
  App gets burstable QoS class
  Can use up to limits, but may be evicted under pressure

If limits == requests:
  Guaranteed QoS class
  Never evicted under pressure
```

## How to Right-Size Memory

1. Run without limits first: `kubectl top pod`
2. Add 20-50% headroom above observed peak
3. Monitor for OOMKills in production: `kubectl get events | grep OOM`

## Real-World Incident

A Redis pod was given `limits.memory: 256Mi` but the dataset grew to 300Mi. OOMKill at 2am during low traffic. Redis restarted cleanly (it's designed for this), but the 30-second restart caused cache misses that cascaded to the database.

**Fix:** `limits.memory: 512Mi` + Redis maxmemory policy `allkeys-lru`.

## Interview Questions

**Q: "What exit code indicates OOMKilled?"**
**A:** Exit code 137 (SIGKILL = signal 9, 128+9=137).

**Q: "How do you prevent OOMKills in production?"**
**A:** Right-size with `kubectl top`, add alerts on memory usage >80%, use VPA for automatic right-sizing, implement memory limits with appropriate headroom.

## Commands

```bash
kubectl top pod -n k8squest
kubectl get events -n k8squest | grep OOM
kubectl describe pod -n k8squest -l app=memory-app | grep -A5 "Last State"
```
""")

level(W9,"level-85-pod-finalizer-stuck",
"Pod Stuck in Terminating",
"Pod has a custom finalizer preventing deletion — stuck in Terminating state",
"Remove the finalizer from the pod so it can be deleted",
250,"intermediate","15m",["finalizers","terminating","kubectl-patch","deletion"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: stuck-pod
  namespace: k8squest
  finalizers:
  - protect.example.io/important-data   # ❌ Custom finalizer, no controller removing it
spec:
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh","-c","sleep 3600"]
    resources:
      requests:
        cpu: "10m"
        memory: "16Mi"
""",
"""\
# The fix is to patch the pod to remove the finalizer.
# Apply the pod first (it will get stuck when you delete it).
# Then run:
#   kubectl patch pod stuck-pod -n k8squest -p '{"metadata":{"finalizers":[]}}' --type=merge
# This removes all finalizers, allowing Kubernetes to complete deletion.

# Alternative solution — recreate without finalizers:
apiVersion: v1
kind: Pod
metadata:
  name: stuck-pod
  namespace: k8squest
  # ✅ No finalizers — pod can be deleted normally
spec:
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh","-c","sleep 3600"]
    resources:
      requests:
        cpu: "10m"
        memory: "16Mi"
""",
"""\
#!/bin/bash
echo "Checking pod finalizers..."
FINALIZERS=$(kubectl get pod stuck-pod -n k8squest -o jsonpath='{.metadata.finalizers}' 2>/dev/null)
PHASE=$(kubectl get pod stuck-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [[ -z "$FINALIZERS" ]]; then
  echo "✅ No finalizers on pod. Phase=$PHASE"
  exit 0
else
  echo "❌ Pod has finalizers: $FINALIZERS (phase=$PHASE)"
  echo "Fix: kubectl patch pod stuck-pod -n k8squest -p '{\"metadata\":{\"finalizers\":[]}}' --type=merge"
  exit 1
fi
""",
"After deleting the pod, it stays in Terminating state for many minutes without ever being removed.",
"Run `kubectl get pod stuck-pod -n k8squest -o yaml | grep -A5 finalizers`. Kubernetes won't delete a pod until all finalizers are removed. Who is supposed to remove this finalizer?",
"The pod has a custom finalizer `protect.example.io/important-data` but no controller is watching to remove it. Remove it manually: `kubectl patch pod stuck-pod -n k8squest -p '{\"metadata\":{\"finalizers\":[]}}' --type=merge`",
"""\
# 🎓 Mission Debrief: Pod Stuck in Terminating

## What Happened
Finalizers are like "pre-delete hooks" stored in `metadata.finalizers`. Kubernetes sets `deletionTimestamp` when you delete an object, but waits for all finalizers to be removed before actually deleting it. If the controller responsible for a finalizer is gone, the object is stuck forever.

## Finalizer Lifecycle

```
kubectl delete pod stuck-pod
    ↓
Kubernetes sets: metadata.deletionTimestamp = now
    ↓
Pod enters "Terminating" state
    ↓
Kubernetes waits for finalizers to be cleared
    ↓ (normally a controller removes the finalizer)
Finalizer list is empty
    ↓
Kubernetes garbage collects the pod
```

## Common Stuck Resources

- Namespaces stuck Terminating (CRDs with finalizers)
- PVCs stuck Terminating (storage has cleanup)
- Custom resources with operator finalizers (operator crashed)

## Emergency Removal

```bash
# Remove all finalizers (CAREFUL — bypasses cleanup logic):
kubectl patch pod stuck-pod -n k8squest \
  -p '{"metadata":{"finalizers":[]}}' \
  --type=merge

# For stuck namespaces:
kubectl get namespace stuck-ns -o json | \
  jq '.spec.finalizers = []' | \
  kubectl replace --raw /api/v1/namespaces/stuck-ns/finalize -f -
```

## Real-World Incident

A custom operator managed database backups via finalizers on StatefulSet pods. The operator crashed during a deployment. All pods became stuck in Terminating — they couldn't be deleted until the operator was fixed and re-deployed to process the finalizers.

## Interview Questions

**Q: "How do you force-delete a pod without waiting for graceful shutdown?"**
**A:** `kubectl delete pod <name> --force --grace-period=0` — but this skips preStop hooks and graceful shutdown. Use only as last resort.

**Q: "What's the difference between `deletionTimestamp` being set and the pod being deleted?"**
**A:** `deletionTimestamp` means delete was requested. Actual deletion happens when finalizers are cleared AND grace period expires.

## Commands

```bash
kubectl get pod stuck-pod -n k8squest -o yaml | grep -A5 finalizers
kubectl patch pod stuck-pod -n k8squest -p '{"metadata":{"finalizers":[]}}' --type=merge
kubectl delete pod stuck-pod -n k8squest --force --grace-period=0  # Last resort
```
""")

level(W9,"level-86-events-quota-exceeded",
"Silent Scaling Failure — Check Events",
"ResourceQuota blocks new pods but failure is only visible in events",
"Increase quota to allow deployment to scale",
200,"intermediate","12m",["events","debugging","ResourceQuota","investigation"],
"""\
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: pod-quota
  namespace: k8squest
spec:
  hard:
    pods: "2"   # ❌ Only allows 2 pods total
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: scaled-app
  namespace: k8squest
spec:
  replicas: 5   # ❌ Wants 5 pods but quota is only 2
  selector:
    matchLabels:
      app: scaled-app
  template:
    metadata:
      labels:
        app: scaled-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: "10m"
            memory: "16Mi"
""",
"""\
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: pod-quota
  namespace: k8squest
spec:
  hard:
    pods: "10"  # ✅ Allow enough pods for the deployment
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: scaled-app
  namespace: k8squest
spec:
  replicas: 5
  selector:
    matchLabels:
      app: scaled-app
  template:
    metadata:
      labels:
        app: scaled-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: "10m"
            memory: "16Mi"
""",
"""\
#!/bin/bash
echo "Checking quota and deployment..."
READY=$(kubectl get deploy scaled-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
QUOTA=$(kubectl get resourcequota pod-quota -n k8squest -o jsonpath='{.spec.hard.pods}' 2>/dev/null)
if [[ "$READY" -ge 5 ]]; then
  echo "✅ Deployment has $READY/5 pods ready. Quota allows $QUOTA pods."
  exit 0
else
  echo "❌ Only $READY/5 pods ready. Check quota: pods hard=$QUOTA"
  kubectl get events -n k8squest --sort-by='.lastTimestamp' | tail -5
  exit 1
fi
""",
"Your deployment shows 5 desired replicas but only 2 pods exist. The deployment seems healthy — no errors visible.",
"Run `kubectl get events -n k8squest --sort-by=.lastTimestamp | tail -10`. Then check `kubectl describe resourcequota -n k8squest` to understand the current limits.",
"The ResourceQuota `pods: 2` limits the namespace to 2 pods total. Your deployment wants 5. Events show: 'exceeded quota: pod-quota'. Increase the quota: update `pods: 10` in the ResourceQuota.",
"""\
# 🎓 Mission Debrief: Silent Scaling Failure

## What Happened
Quota violations don't always cause obvious errors. The Deployment shows `DESIRED: 5 CURRENT: 2` but without checking events, the root cause isn't obvious.

## Kubernetes Events — Your Debugging Best Friend

```bash
# All events in namespace, newest first:
kubectl get events -n k8squest --sort-by='.lastTimestamp'

# Filter by reason:
kubectl get events -n k8squest --field-selector reason=FailedCreate

# Watch events in real-time:
kubectl get events -n k8squest -w

# Events for a specific object:
kubectl describe deployment scaled-app -n k8squest | grep -A20 Events
```

## Common Event Reasons

| Reason | Meaning |
|--------|---------|
| `FailedCreate` | ReplicaSet failed to create pod (quota, admission, etc.) |
| `BackOff` | Container crashing repeatedly |
| `Pulled` | Image pulled successfully |
| `Failed` | Image pull failed |
| `OOMKilling` | OOM killer fired |
| `Evicted` | Pod evicted (disk/memory pressure) |

## Event Retention

Events are only kept for 1 hour by default. For production debugging, stream events to a logging system (Elasticsearch, CloudWatch, etc.).

## Real-World Monitoring

Production clusters should alert on:
- `FailedCreate` events (quota, policy violations)
- High restart counts
- OOMKilling events
- Node pressure events

## Commands

```bash
kubectl get events -n k8squest --sort-by='.lastTimestamp'
kubectl describe replicaset -n k8squest -l app=scaled-app | tail -20
kubectl describe resourcequota pod-quota -n k8squest
```
""")

level(W9,"level-87-container-debug-crash",
"Debug Crashing Container",
"Container uses wrong command — must use kubectl debug or logs to find root cause",
"Fix the container command so the pod runs successfully",
250,"intermediate","15m",["kubectl-debug","logs","CrashLoopBackOff","debugging"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: crash-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh","-c","echo Starting; nonexistent-command; echo Done"]
    # ❌ 'nonexistent-command' doesn't exist — pod will crash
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
  name: crash-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh","-c","echo Starting; echo hello-world; echo Done; sleep 3600"]
    # ✅ All commands exist — pod runs successfully
    resources:
      requests:
        cpu: "10m"
        memory: "16Mi"
""",
"""\
#!/bin/bash
echo "Checking pod status..."
PHASE=$(kubectl get pod crash-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
RESTARTS=$(kubectl get pod crash-pod -n k8squest -o jsonpath='{.status.containerStatuses[0].restartCount}' 2>/dev/null)
if [[ "$PHASE" == "Running" && "${RESTARTS:-0}" -eq 0 ]]; then
  echo "✅ Pod is Running with 0 restarts!"
  exit 0
else
  echo "❌ Pod phase=$PHASE restarts=$RESTARTS"
  kubectl logs crash-pod -n k8squest 2>/dev/null || true
  exit 1
fi
""",
"Your pod is in CrashLoopBackOff. You need to figure out what's wrong by looking at the logs.",
"Run `kubectl logs crash-pod -n k8squest` — if the pod just crashed, add `--previous` flag. Look at the output to understand what command failed.",
"The container runs `nonexistent-command` which doesn't exist in busybox. The logs show: `sh: nonexistent-command: not found`. Replace it with a valid command like `echo hello-world`.",
"""\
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
kubectl debug -it crash-pod -n k8squest \
  --image=busybox \
  --target=app \
  --copy-to=debug-pod

# Debug copy of pod with different image
kubectl debug crash-pod -n k8squest \
  --copy-to=debug-copy \
  --set-image=app=busybox \
  -it -- sh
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
""")

level(W9,"level-88-log-previous-crashes",
"Find Root Cause in Previous Logs",
"Container crashes due to wrong env variable — must find cause in previous container logs",
"Fix the environment variable causing the container to crash",
200,"intermediate","10m",["kubectl-logs","previous","debugging","environment-variables"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: env-crash-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: env-crash-app
  template:
    metadata:
      labels:
        app: env-crash-app
    spec:
      containers:
      - name: app
        image: busybox:1.36
        command: ["sh","-c","if [ \"$APP_MODE\" = \"crash\" ]; then echo 'ERROR: crash mode enabled!' >&2; exit 1; fi; echo 'App running'; sleep 3600"]
        env:
        - name: APP_MODE
          value: "crash"   # ❌ Forces container to crash
        resources:
          requests:
            cpu: "10m"
            memory: "16Mi"
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: env-crash-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: env-crash-app
  template:
    metadata:
      labels:
        app: env-crash-app
    spec:
      containers:
      - name: app
        image: busybox:1.36
        command: ["sh","-c","if [ \"$APP_MODE\" = \"crash\" ]; then echo 'ERROR: crash mode enabled!' >&2; exit 1; fi; echo 'App running'; sleep 3600"]
        env:
        - name: APP_MODE
          value: "production"   # ✅ Normal mode — app runs successfully
        resources:
          requests:
            cpu: "10m"
            memory: "16Mi"
""",
"""\
#!/bin/bash
echo "Checking deployment..."
READY=$(kubectl get deploy env-crash-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
MODE=$(kubectl get deploy env-crash-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].env[0].value}' 2>/dev/null)
if [[ "$READY" -ge 1 && "$MODE" != "crash" ]]; then
  echo "✅ Deployment ready. APP_MODE=$MODE"
  exit 0
else
  echo "❌ readyReplicas=$READY APP_MODE=$MODE"
  exit 1
fi
""",
"Pod keeps restarting. You need to look at the error output from the last crash.",
"Run `kubectl logs -n k8squest -l app=env-crash-app`. If pod already restarted, add `--previous` to see the crashed container's output. What does the error say?",
"The logs from the crashed container (`--previous`) show: `ERROR: crash mode enabled!`. The `APP_MODE=crash` environment variable triggers the failure. Change it to `APP_MODE=production`.",
"""\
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
""")

level(W9,"level-89-cpu-throttling",
"App Slow Due to CPU Throttling",
"Container CPU limit is absurdly low causing severe throttling",
"Set a reasonable CPU limit so the app can run at normal speed",
200,"intermediate","10m",["CPU","throttling","limits","performance"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: throttled-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: throttled-app
  template:
    metadata:
      labels:
        app: throttled-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: "1m"    # ❌ 1 millicpu = 0.001 CPU cores
          limits:
            cpu: "5m"    # ❌ Severely throttled — nginx barely works
            memory: "64Mi"
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: throttled-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: throttled-app
  template:
    metadata:
      labels:
        app: throttled-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: "100m"    # ✅ 0.1 CPU cores — reasonable for nginx
          limits:
            cpu: "500m"    # ✅ Allows bursting to 0.5 cores
            memory: "64Mi"
""",
"""\
#!/bin/bash
echo "Checking CPU limits..."
CPU_LIMIT=$(kubectl get deploy throttled-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.limits.cpu}' 2>/dev/null)
READY=$(kubectl get deploy throttled-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
# Parse millicores
MILLIS=$(echo "$CPU_LIMIT" | sed 's/m//')
if [[ "$READY" -ge 1 && "${MILLIS:-0}" -ge 100 ]]; then
  echo "✅ CPU limit=$CPU_LIMIT, deployment ready=$READY"
  exit 0
else
  echo "❌ CPU limit=$CPU_LIMIT (too low), ready=$READY"
  exit 1
fi
""",
"Your nginx deployment is running but responding extremely slowly to all requests.",
"Run `kubectl top pod -n k8squest -l app=throttled-app` (if metrics-server is available). Then check: `kubectl get deploy throttled-app -n k8squest -o yaml | grep -A5 resources`.",
"The CPU limit is `5m` (5 millicores = 0.005 CPU cores). CPU throttling kicks in when a container tries to use more than its limit. Nginx needs at least 50m-100m to function normally. Set `limits.cpu: 500m` and `requests.cpu: 100m`.",
"""\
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
""")

level(W9,"level-90-nodeselector-no-label",
"Pod Pending — NodeSelector Label Missing",
"Pod requires disktype=ssd label but no nodes are labeled — pod stays Pending",
"Remove the nodeSelector or label a node appropriately",
200,"intermediate","10m",["nodeSelector","pending","scheduling","node-labels"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: ssd-pod
  namespace: k8squest
spec:
  nodeSelector:
    disktype: ssd   # ❌ No nodes have this label — pod Pending forever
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
apiVersion: v1
kind: Pod
metadata:
  name: ssd-pod
  namespace: k8squest
spec:
  # ✅ Removed nodeSelector — scheduler picks any available node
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
echo "Checking pod scheduling..."
PHASE=$(kubectl get pod ssd-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
NS=$(kubectl get pod ssd-pod -n k8squest -o jsonpath='{.spec.nodeSelector}' 2>/dev/null)
if [[ "$PHASE" == "Running" ]]; then
  echo "✅ Pod is Running! nodeSelector=$NS"
  exit 0
else
  echo "❌ Pod phase=$PHASE nodeSelector=$NS"
  kubectl describe pod ssd-pod -n k8squest | grep -A5 Events
  exit 1
fi
""",
"Pod is in Pending state. Resources appear to be available on the cluster.",
"Run `kubectl describe pod ssd-pod -n k8squest` — look at Events. Then run `kubectl get nodes --show-labels` — do any nodes have the label the pod requires?",
"The pod requires `disktype=ssd` but no nodes have this label. Either: (1) Remove the `nodeSelector` block to schedule on any node, or (2) Label a node: `kubectl label node <node-name> disktype=ssd`.",
"""\
# 🎓 Mission Debrief: Pod Pending — NodeSelector Label Missing

## What Happened
nodeSelector requires an exact label match on the node. If no node has the required label, the pod waits indefinitely in Pending state.

## Debugging Pending Pods — Systematic Approach

```
1. kubectl get pods -n <ns>           → See which pods are Pending
2. kubectl describe pod <pod> -n <ns> → Events: tells you WHY
3. Read the event message:
   "0/3 nodes are available: 3 node(s) didn't match Pod's node affinity/selector"
   → Check nodeSelector / affinity

   "0/3 nodes are available: Insufficient cpu"
   → Check resource requests vs node capacity

   "0/3 nodes are available: node(s) had taint {key:val}, that the pod didn't tolerate"
   → Check tolerations
```

## nodeSelector vs Affinity Trade-offs

| Feature | nodeSelector | nodeAffinity |
|---------|-------------|-------------|
| Operators | Only = | In, NotIn, Exists, Gt, Lt |
| Soft preference | No | Yes (preferred) |
| Logic | AND only | AND + OR |
| Readability | Simple | Verbose |

## Labeling Strategy

For real SSD vs HDD scenarios:
```bash
# Label nodes based on actual hardware
kubectl label node worker-1 disktype=ssd
kubectl label node worker-2 disktype=hdd
kubectl label node worker-3 disktype=ssd
```

## Interview Questions

**Q: "A pod is in Pending. Walk me through your debugging process."**
**A:** `kubectl describe pod` → Events section → check for: nodeSelector/affinity mismatch, resource exhaustion, taints/tolerations, PVC not found, image pull issues.

## Commands

```bash
kubectl get nodes --show-labels | grep disktype
kubectl label node <node-name> disktype=ssd
kubectl describe pod ssd-pod -n k8squest | grep -A10 Events
```
""")

print("\nAll World 8-9 levels created!")
