## Level 121: Service Types

- **ClusterIP**: Internal cluster access only (default)
- **NodePort**: Exposes on each node's IP at static port (30000-32767)
- **LoadBalancer**: Creates external LB (cloud providers)
- **ExternalName**: DNS CNAME alias

For the CKA exam: NodePort is common for exposing services in kubeadm clusters.