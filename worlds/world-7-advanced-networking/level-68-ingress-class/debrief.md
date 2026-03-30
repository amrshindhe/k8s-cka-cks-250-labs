# 🎓 Mission Debrief: Ingress Class Not Found

## What Happened
Multiple ingress controllers can coexist in a cluster. The `ingressClassName` field tells Kubernetes which controller should handle this Ingress. A wrong class means no controller picks it up, so no routing happens.

## IngressClass Architecture

```
Cluster has:
  IngressClass "nginx"  → nginx-ingress-controller pod
  IngressClass "traefik" → traefik pod

Ingress A: ingressClassName: nginx   → handled by nginx
Ingress B: ingressClassName: traefik → handled by traefik
Ingress C: ingressClassName: unknown → IGNORED by all controllers
```

## Finding Available IngressClasses

```bash
kubectl get ingressclass
# NAME    CONTROLLER                             PARAMETERS
# nginx   k8s.io/ingress-nginx                   <none>
```

## Default IngressClass

If an IngressClass has annotation `ingressclass.kubernetes.io/is-default-class: "true"`, ingresses without `ingressClassName` use it automatically.

```bash
kubectl get ingressclass -o yaml | grep -A2 is-default-class
```

## Legacy Method (Annotation)

Pre-1.18 used annotation instead of spec field:
```yaml
# Old way (still works in many controllers):
annotations:
  kubernetes.io/ingress.class: "nginx"
```

## Real-World Incident

A team installed Traefik ingress alongside their existing NGINX ingress. An engineer then created a new Ingress without specifying ingressClassName. It defaulted to an old annotation style for NGINX, but the new cluster had both controllers. 2 days of debugging routing issues.

## Interview Questions

**Q: "How do you run multiple ingress controllers in the same cluster?"**
**A:** Create separate IngressClass objects for each controller, specify `ingressClassName` on each Ingress, and ensure each controller only watches its own class.

## Commands

```bash
kubectl get ingressclass
kubectl describe ingress my-ingress -n k8squest
kubectl get ingress my-ingress -n k8squest  # Check ADDRESS column
```
