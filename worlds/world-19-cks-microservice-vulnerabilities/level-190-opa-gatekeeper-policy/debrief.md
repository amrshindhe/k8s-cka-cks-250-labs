## Level 190: OPA Gatekeeper

Gatekeeper extends Kubernetes with policy enforcement:
1. **ConstraintTemplate**: Defines policy in Rego language
2. **Constraint**: Instantiates the template with parameters

Gatekeeper runs as admission webhook. Violations are blocked at apply time. Also supports audit mode. Alternative: Kyverno (no Rego, uses YAML-based policies). Both are valid for CKS.