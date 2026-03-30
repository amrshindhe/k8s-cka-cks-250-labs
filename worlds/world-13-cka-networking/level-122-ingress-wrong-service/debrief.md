## Level 122: Ingress 503 Errors

503 Service Unavailable from Ingress means the backend service isn't reachable. Check:
1. Service name matches exactly (case-sensitive)
2. Service port matches
3. Service selector matches pod labels
4. Pods are Running and Ready

`kubectl describe ingress` shows backend status including pod counts.