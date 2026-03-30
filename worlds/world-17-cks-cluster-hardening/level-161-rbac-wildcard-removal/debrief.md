## Level 161: RBAC Wildcard Permissions

Wildcard RBAC rules are dangerous:
- `verbs: ["*"]` = can delete, escalate, exec into pods, etc.
- `resources: ["*"]` = access secrets, tokens, everything
- `apiGroups: ["*"]` = includes CRDs, admission webhooks

RBac audit tools: `kubectl-who-can`, `rbac-tool`, `audit2rbac`. Always enumerate minimum required permissions.