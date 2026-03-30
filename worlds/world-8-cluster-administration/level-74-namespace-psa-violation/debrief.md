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
