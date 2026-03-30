# 🎓 Mission Debrief: Service TargetPort Mismatch

## What Happened
Three different port concepts in Kubernetes Services:

```
Client → Service.port → (NAT) → Pod.targetPort
  80          80                       8080  ← MISMATCH causes "Connection refused"
  80          80                       80   ← CORRECT
```

## Port vs TargetPort vs ContainerPort

| Field | Location | Meaning |
|-------|----------|---------|
| `port` | Service spec | Port clients connect to |
| `targetPort` | Service spec | Port on the pod |
| `containerPort` | Container spec | Informational only (not enforced) |

**containerPort is just documentation!** It doesn't actually open/close any ports. The container port is whatever port the process listens on. containerPort just makes it explicit.

## Named Port Trick

You can use named ports to avoid numeric mistakes:

```yaml
# In Deployment:
ports:
- name: http
  containerPort: 80

# In Service:
ports:
- port: 80
  targetPort: http   # ← references the named port
```

If the container port number changes, update only the Deployment. The Service automatically picks up the new port via the name.

## Real-World Incident

A team deployed a new microservice that was supposed to run on port 8080. They wrote the Service first (targetPort: 8080), then a junior dev wrote the Deployment with containerPort: 3000. Connection refused for all users.

## Interview Questions

**Q: "Does containerPort: 80 actually open port 80 on the container?"**
**A:** No. containerPort is purely informational/documentation. The port is opened by whatever process runs in the container. containerPort doesn't configure any firewall rules.

## Commands

```bash
kubectl get svc nginx-service -n k8squest -o yaml
kubectl get endpoints nginx-service -n k8squest  # Shows actual pod IPs:ports
kubectl exec -n k8squest <pod> -- netstat -tlnp  # What ports is container listening on?
```
