## Level 126: Ingress TLS Secrets

Ingress TLS requires a Secret of type `kubernetes.io/tls` with keys:
- `tls.crt`: PEM-encoded certificate
- `tls.key`: PEM-encoded private key

The secret must be in the **same namespace** as the Ingress. If the secret doesn't exist, the Ingress controller falls back to its default certificate (or returns TLS errors).