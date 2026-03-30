## Level 183: Secrets in Env Vars

Never put secrets directly in env var `value` fields - they appear in:
- Pod specs (readable by anyone with pod access)
- kubectl describe output
- Admission webhook logs

Use `valueFrom.secretKeyRef` to reference Secret objects. Even better: use external secret managers (Vault, AWS Secrets Manager) with CSI driver or External Secrets Operator.