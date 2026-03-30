# 🎓 Mission Debrief: Headless Service Has Wrong Selector

## What Happened
A Headless Service (clusterIP: None) has no virtual IP. Instead, DNS queries return the individual pod IPs directly. For this to work, the selector must match the pods. A wrong selector means zero endpoints, zero DNS results.

## Headless Service vs Regular Service

```
Regular Service (ClusterIP):
  DNS → 10.96.100.50 (virtual IP) → kube-proxy → Pod-A or Pod-B

Headless Service (clusterIP: None):
  DNS → [10.0.0.4, 10.0.0.5, 10.0.0.6] (actual pod IPs)
```

## Why Use Headless Services?

**StatefulSets** use them for stable pod DNS addresses:
```
mysql-0.mysql-headless.k8squest.svc.cluster.local → 10.0.0.4
mysql-1.mysql-headless.k8squest.svc.cluster.local → 10.0.0.5
mysql-2.mysql-headless.k8squest.svc.cluster.local → 10.0.0.6
```

**Use cases:**
- Database clustering (MySQL Group Replication, Cassandra, MongoDB ReplicaSet)
- Client-side load balancing
- Service discovery without kube-proxy

## StatefulSet + Headless Service Pattern

```yaml
# Service must be created BEFORE the StatefulSet
apiVersion: v1
kind: Service
metadata:
  name: mysql-headless  # ← matches StatefulSet.spec.serviceName
spec:
  clusterIP: None
  selector:
    app: mysql  # ← must match pod labels
---
apiVersion: apps/v1
kind: StatefulSet
spec:
  serviceName: mysql-headless  # ← references the service
```

## Interview Questions

**Q: "What's the DNS name pattern for StatefulSet pods?"**
**A:** `<pod-name>.<headless-service>.<namespace>.svc.cluster.local`
Example: `mysql-0.mysql-headless.k8squest.svc.cluster.local`

**Q: "Why do StatefulSets need a headless service?"**
**A:** To give each pod a stable, predictable DNS identity. Each pod keeps its name (mysql-0, mysql-1) even if rescheduled.

## Commands

```bash
kubectl get endpoints mysql-headless -n k8squest
kubectl get pods -n k8squest --show-labels
kubectl run test --image=busybox -n k8squest --rm -it -- nslookup mysql-headless
```
