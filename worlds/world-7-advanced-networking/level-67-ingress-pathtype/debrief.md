# 🎓 Mission Debrief: Ingress Path Not Matching

## What Happened
Kubernetes Ingress supports three pathType values that determine how the path field is matched against incoming requests.

## PathType Comparison

| pathType | Path: /api | Matches |
|----------|-----------|---------|
| Exact | /api | Only `/api` exactly |
| Prefix | /api | `/api`, `/api/`, `/api/users`, `/api/v2/items` |
| ImplementationSpecific | /api | Depends on ingress controller |

## Prefix Matching Rules

```
path: /api/v1
Matches:  /api/v1, /api/v1/, /api/v1/users, /api/v1/orders/123
No match: /api, /api/v2, /api-v1
```

The longest matching path wins when multiple rules exist.

## Common Ingress Routing Patterns

```yaml
# Route by path prefix (most common)
- path: /api
  pathType: Prefix
  backend: {service: {name: api, port: {number: 8080}}}
- path: /
  pathType: Prefix
  backend: {service: {name: web, port: {number: 80}}}

# Exact match for health check
- path: /healthz
  pathType: Exact
  backend: {service: {name: web, port: {number: 80}}}
```

## Interview Questions

**Q: "How does Ingress determine which rule to use when multiple paths match?"**
**A:** Longest matching path wins. Exact matches take priority over Prefix matches of the same length.

**Q: "What's ImplementationSpecific pathType?"**
**A:** Behavior is defined by the ingress controller. NGINX uses its own regex. This is useful for advanced routing but makes configs less portable.

## Commands

```bash
kubectl get ingress -n k8squest
kubectl describe ingress api-ingress -n k8squest
```
