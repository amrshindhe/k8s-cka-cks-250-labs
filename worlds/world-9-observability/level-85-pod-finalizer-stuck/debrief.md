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
kubectl patch pod stuck-pod -n k8squest   -p '{"metadata":{"finalizers":[]}}'   --type=merge

# For stuck namespaces:
kubectl get namespace stuck-ns -o json |   jq '.spec.finalizers = []' |   kubectl replace --raw /api/v1/namespaces/stuck-ns/finalize -f -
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
