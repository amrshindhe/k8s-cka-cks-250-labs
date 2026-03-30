## Level 206: CKS Audit Policy

CKS exam audit policy requirements:
- **RequestResponse**: secrets, configmaps, RBAC resources (full request+response body)
- **Request**: pods, services, PVCs (request body only)
- **Metadata**: nodes, system resources (metadata only)
- **None**: high-volume read operations from system components

Balance security visibility with log volume. Omit RequestReceived stage to reduce noise.