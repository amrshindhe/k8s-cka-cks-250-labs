# 🎓 Mission Debrief: Multi-Port Service Missing Names

## What Happened
Kubernetes requires that each port in a Service has a `name` field when the Service has multiple ports. This is a strict API validation rule.

## Service Port Rules

| Ports | Name Required? |
|-------|---------------|
| 1 port | Optional |
| 2+ ports | **Required** (must be unique) |

## Why Names Matter

Port names enable:
1. **Ingress** backends to reference ports by name instead of number
2. **istio** and service meshes to identify traffic protocols
3. **Endpoint discovery** to match ports when pod and service port numbers differ

```yaml
# Ingress can reference by name:
backend:
  service:
    name: web-service
    port:
      name: http   # ← references the named port
```

## Port Name Conventions

The name you choose matters for protocol detection in some tools:

| Name prefix | Protocol hint |
|-------------|--------------|
| `http` | HTTP/1.1 |
| `https` | HTTPS |
| `grpc` | gRPC |
| `tcp` | Raw TCP |
| `h2c` | HTTP/2 cleartext |

## Interview Questions

**Q: "Can two ports in the same Service have the same name?"**
**A:** No. Port names must be unique within a Service.

**Q: "Why use named ports instead of port numbers in Ingress?"**
**A:** Named ports are more resilient to port number changes and more readable.

## Commands

```bash
kubectl apply -f service.yaml  # See validation error
kubectl describe svc web-service -n k8squest
kubectl get svc web-service -n k8squest -o yaml
```
