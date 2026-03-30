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
