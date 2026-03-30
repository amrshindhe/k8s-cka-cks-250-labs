# 🎓 Mission Debrief: NetworkPolicy Blocks DNS

## What Happened
When you add an Egress NetworkPolicy, it creates an explicit whitelist — only listed traffic is allowed. Port 53 (DNS) must be explicitly allowed. Without it, pods can't resolve service names like `web-service.k8squest.svc.cluster.local`.

## DNS in Kubernetes

```
Pod needs to connect to "backend-service"
        ↓
Pod queries CoreDNS (kube-dns) on port 53 UDP
        ↓  ← BLOCKED if no egress rule for port 53
CoreDNS returns: 10.96.100.50 (ClusterIP)
        ↓
Pod connects to 10.96.100.50
```

## Required Egress for Most Apps

```yaml
egress:
# DNS (ALWAYS required with egress policies)
- ports:
  - port: 53
    protocol: UDP
  - port: 53
    protocol: TCP
# API server (if pod needs to call K8s API)
- ports:
  - port: 443
    protocol: TCP
  to:
  - ipBlock:
      cidr: <API-server-CIDR>
# Your app's dependencies
- ports:
  - port: 5432   # PostgreSQL
    protocol: TCP
```

## The "Default Deny" Pattern

A common security pattern is:
1. Add a "default deny" NetworkPolicy (empty egress/ingress rules)
2. Add specific "allow" policies for required traffic
3. ALWAYS include DNS in egress allows

```yaml
# Default deny all
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
  # No ingress/egress rules = deny all
```

## Real-World Incident

A security team implemented namespace isolation with `deny-all-egress`. They forgot to add DNS. All 40 microservices in the namespace failed immediately as none could resolve service names. 35-minute outage.

## Interview Questions

**Q: "Why must DNS be explicitly allowed in egress NetworkPolicies?"**
**A:** NetworkPolicies are additive whitelists. Once an Egress policy exists, only explicitly listed traffic is allowed. DNS (port 53) is not special — it must be whitelisted like any other port.

**Q: "What IP does CoreDNS run on?"**
**A:** Typically `10.96.0.10` (kube-dns service ClusterIP). You can verify with `kubectl get svc kube-dns -n kube-system`.

## Commands

```bash
# Test DNS from inside a pod
kubectl run test-dns --image=busybox:1.36 -n k8squest --rm -it -- nslookup kubernetes.default

# Check CoreDNS service IP
kubectl get svc kube-dns -n kube-system

# View NetworkPolicy
kubectl describe networkpolicy restrict-egress -n k8squest
```
