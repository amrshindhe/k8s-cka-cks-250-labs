## Level 159: Principle of Least Privilege

`cluster-admin` gives full superuser access to everything in the cluster. If an app with cluster-admin is compromised, the attacker gets total cluster control. Best practices:
1. Never assign cluster-admin to application SAs
2. Use namespace-scoped Roles (not ClusterRoles) when possible
3. Grant only the specific verbs and resources needed
4. Audit with: `kubectl get clusterrolebinding -o json | jq '.items[] | select(.roleRef.name=="cluster-admin")'`