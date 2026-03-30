## Level 193: Image Signing with Cosign

Cosign (Sigstore) provides image signing:
```bash
# Sign
cosign sign --key cosign.key myimage:v1.0
# Verify  
cosign verify --key cosign.pub myimage:v1.0
```

Keyless signing uses OIDC (GitHub Actions, GKE Workload Identity) - no long-lived keys. Enforce verified images with admission webhooks: Policy Controller, Kyverno, or OPA Gatekeeper.