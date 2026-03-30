## Level 138: Pod Volume PVC Not Found

Pods stay Pending when a referenced PVC doesn't exist. The error appears in pod events: 'persistentvolumeclaim "missing-pvc" not found'. PVCs must be in the same namespace as the pod. Always create PVCs before pods that depend on them.