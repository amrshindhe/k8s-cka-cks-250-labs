## Level 119: Tracking Deployment History

The `kubernetes.io/change-cause` annotation is shown in `kubectl rollout history`. It helps identify what changed in each revision. Set it with:
```bash
kubectl annotate deployment web-app kubernetes.io/change-cause="Updated image"
```
Or in the YAML metadata.annotations section. Then `kubectl rollout undo` can roll back to specific revisions.