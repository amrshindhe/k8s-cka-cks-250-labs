## Level 184: RBAC ResourceNames

`resourceNames` restricts access to specific named resources:
```yaml
rules:
- resources: ["secrets"]
  verbs: ["get"]
  resourceNames: ["my-secret", "another-secret"]
```

Note: `list` and `watch` verbs don't work with resourceNames (they list all). For secret access, use only `get` with specific resourceNames. This follows least-privilege - app gets only what it needs.