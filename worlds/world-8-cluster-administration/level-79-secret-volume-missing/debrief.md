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
kubectl create secret generic my-secret   --from-literal=password=secret123

# From files
kubectl create secret generic tls-certs   --from-file=tls.crt=./cert.pem   --from-file=tls.key=./key.pem
```

## Commands

```bash
kubectl get secrets -n k8squest
kubectl describe secret app-credentials -n k8squest
kubectl get pod -n k8squest -l app=secure-app -o yaml | grep -A10 volumes
```
