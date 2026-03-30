## Level 147: ServiceAccount RBAC 403

ServiceAccounts are identities for pods. By default, they have no permissions. To grant access:
1. Create Role (namespace) or ClusterRole (cluster-wide)
2. Create RoleBinding or ClusterRoleBinding
3. Reference SA in subjects

Debug: `kubectl auth can-i <verb> <resource> --as=system:serviceaccount:<ns>:<sa>`