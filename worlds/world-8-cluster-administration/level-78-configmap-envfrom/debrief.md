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
