## Level 237: Validating Admission Webhooks

Webhook types:
- **Validating**: Rejects invalid requests (read-only)
- **Mutating**: Modifies requests (can add defaults)

Webhook server must:
- Serve HTTPS with valid certificate
- Accept AdmissionReview objects
- Return AdmissionResponse with allowed: true/false

For CRD validation, use openAPIV3Schema in CRD spec first (no webhook needed). Webhooks for complex cross-field validation logic.