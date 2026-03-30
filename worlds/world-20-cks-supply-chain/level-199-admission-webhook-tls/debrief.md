## Level 199: Admission Webhook Failures

Webhook failure policies:
- **Fail**: Block operation if webhook is unavailable (default, safer)
- **Ignore**: Allow operation if webhook is unavailable (less secure)

For expired certs:
1. Set failurePolicy: Ignore temporarily to restore pod creation
2. Renew cert, update secret and caBundle
3. Revert to Fail

Use cert-manager for automatic certificate rotation.