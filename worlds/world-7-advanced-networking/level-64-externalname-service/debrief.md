# 🎓 Mission Debrief: ExternalName Service Wrong DNS Target

## What Happened
An ExternalName Service is a DNS alias (CNAME). When pods query the service name, CoreDNS returns the CNAME target. A wrong target means all connections fail.

## ExternalName Service Use Cases

```
App queries: database.k8squest.svc.cluster.local
                        ↓  (CNAME redirect)
         mysql.database.svc.cluster.local
```

**1. Cross-namespace service access (alias):**
```yaml
# In namespace "frontend", create alias for backend service
spec:
  type: ExternalName
  externalName: api.backend.svc.cluster.local
```

**2. External database abstraction:**
```yaml
# Point to managed DB outside cluster
spec:
  type: ExternalName
  externalName: mydb.us-east-1.rds.amazonaws.com
```

**3. Migration strategy:**
Start pointing at external, then flip to internal without changing app code.

## ExternalName Limitations
- No port mapping (unlike ClusterIP services)
- No load balancing
- Only works for TCP/UDP (not HTTP-specific features)
- TLS certificates may not match CNAME

## Kubernetes DNS Format

```
<service>.<namespace>.svc.<cluster-domain>
   mysql  . database  .svc.cluster.local
```

Shortcuts (within same namespace):
- Just `mysql` works within `database` namespace
- `mysql.database` works from any namespace

## Interview Questions

**Q: "How do you migrate from an external database to an in-cluster one with zero app changes?"**
**A:** Use ExternalName service during migration. Initially point to external DB, then update externalName to the in-cluster service once migration is complete. Apps never change their connection string.

## Commands

```bash
kubectl get svc -n k8squest
kubectl describe svc database -n k8squest
kubectl run test --image=busybox:1.36 -n k8squest --rm -it -- nslookup database
```
