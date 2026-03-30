## Level 233: RBAC Security Audit

RBAC audit checklist:
1. Who has cluster-admin? `kubectl get clusterrolebinding -o json | jq '... | select(.roleRef.name=="cluster-admin")'`
2. Who has wildcards? `kubectl get role,clusterrole -o json | jq '... | select(.rules[].verbs[] == "*")'`
3. Any system:authenticated bindings? 
4. SAs with unnecessary permissions?

Tools: kubectl-who-can, rbac-tool, audit2rbac