# 🎓 Mission Debrief: Ingress TLS Secret Not Found

## What Happened
Kubernetes Ingress TLS requires a Secret of type `kubernetes.io/tls` containing a valid certificate and private key. When the referenced secret doesn't exist, the ingress controller can't configure HTTPS.

## TLS Secret Format

```yaml
apiVersion: v1
kind: Secret
type: kubernetes.io/tls
metadata:
  name: my-tls-secret
  namespace: my-namespace   # Must be SAME namespace as Ingress!
data:
  tls.crt: <base64 encoded certificate>
  tls.key: <base64 encoded private key>
```

## Creating TLS Secrets

**From files:**
```bash
kubectl create secret tls my-tls   --cert=path/to/tls.crt   --key=path/to/tls.key   -n k8squest
```

**Self-signed (for testing):**
```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048   -keyout tls.key -out tls.crt -subj "/CN=app.example.com"
kubectl create secret tls app-tls   --cert=tls.crt --key=tls.key -n k8squest
```

**Using cert-manager (production):**
```yaml
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: app-cert
spec:
  secretName: app-tls-secret
  issuerRef:
    name: letsencrypt-prod
  dnsNames:
  - app.example.com
```

## Important Notes
- Secret MUST be in the same namespace as the Ingress
- Secret type must be `kubernetes.io/tls` (not generic)
- Certificate CN or SAN must match the Ingress host

## Real-World Incident

An ops team rotated their TLS certificates but created the new secret with a different name. The old secret expired, HTTPS stopped working. All API calls from mobile apps (which enforced HTTPS) failed for 45 minutes.

## Interview Questions

**Q: "How do you automate TLS certificate management in Kubernetes?"**
**A:** Use cert-manager with Let's Encrypt. Deploy cert-manager, create an Issuer/ClusterIssuer, then annotate your Ingress with `cert-manager.io/cluster-issuer: letsencrypt-prod` and cert-manager automatically creates and renews the secret.

## Commands

```bash
kubectl get secret -n k8squest --field-selector type=kubernetes.io/tls
kubectl describe ingress web-ingress -n k8squest
kubectl create secret tls my-tls --cert=cert.crt --key=key.key -n k8squest
```
