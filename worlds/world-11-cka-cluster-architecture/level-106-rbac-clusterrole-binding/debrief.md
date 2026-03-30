## Level 106: ClusterRole Bound to Wrong Scope

Key distinction:
- **RoleBinding**: Grants permissions within a single namespace
- **ClusterRoleBinding**: Grants permissions cluster-wide

Cluster-scoped resources (nodes, PVs, namespaces) can ONLY be accessed via ClusterRoleBinding. Even if you bind a ClusterRole with a RoleBinding, the scope is limited to that namespace.