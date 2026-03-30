## Level 162: Disable SA Token Auto-Mount

By default, Kubernetes mounts a service account token in every pod at `/var/run/secrets/kubernetes.io/serviceaccount/`. If an app doesn't use the Kubernetes API, this token is unnecessary and expands the attack surface. Disable it:
- Per pod: `spec.automountServiceAccountToken: false`
- Per SA: `serviceaccount.spec.automountServiceAccountToken: false`