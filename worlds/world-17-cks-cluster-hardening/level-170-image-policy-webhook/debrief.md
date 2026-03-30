## Level 170: Image Policy Webhook

ImagePolicyWebhook blocks pods with images that don't pass policy:
- Only allow images from trusted registries
- Require image digest pinning
- Block :latest tags
- Require vulnerability scans

Alternatives: OPA Gatekeeper, Kyverno, Trivy admission controller. For CKS: know how to configure ImagePolicyWebhook in admission config.