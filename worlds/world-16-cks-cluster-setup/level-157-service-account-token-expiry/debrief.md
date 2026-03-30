## Level 157: Short-Lived Service Account Tokens

Legacy SA tokens (kubernetes.io/service-account-token) never expire - a major security risk if leaked. Since K8s 1.22, projected service account tokens are used automatically:
- Auto-mounted at `/var/run/secrets/kubernetes.io/serviceaccount/token`
- Expire after 1 hour (default)
- Can be customized with `expirationSeconds`

Never create manual SA token secrets in production.