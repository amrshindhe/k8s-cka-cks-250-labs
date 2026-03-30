## Level 194: Kyverno Policies

Kyverno is a Kubernetes-native policy engine:
- Uses YAML (no Rego)
- Validate, mutate, generate, clean resources
- ClusterPolicy: cluster-wide. Policy: namespace-scoped.

`validationFailureAction`:
- `Enforce`: Block violations
- `Audit`: Log but allow

For CKS: understand Kyverno as alternative to OPA Gatekeeper.