## Level 103: Service Account Cannot List Pods

RBAC verbs map to API operations:
- **get**: Retrieve a specific resource
- **list**: List all resources of that type
- **watch**: Stream updates
- **create**, **update**, **patch**, **delete**: Mutation verbs

`kubectl get pods` requires the `list` verb, not just `get`.