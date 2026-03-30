# 🎓 Mission Debrief: Pod Using Wrong Custom DNS Server

## What Happened
`dnsPolicy: None` tells Kubernetes to ignore all default DNS settings. The pod only uses what's in `dnsConfig`. With a wrong nameserver, all DNS fails.

## DNS Policies

| Policy | Behavior |
|--------|---------|
| `ClusterFirst` | CoreDNS first, then host DNS (default) |
| `ClusterFirstWithHostNet` | Like ClusterFirst but for hostNetwork pods |
| `Default` | Uses node's `/etc/resolv.conf` |
| `None` | Only use `dnsConfig` (very custom) |

## When to Use dnsConfig

```yaml
# Add custom search domains (keep ClusterFirst):
dnsPolicy: ClusterFirst
dnsConfig:
  searches:
  - mycompany.internal
  options:
  - name: ndots
    value: "2"
```

## /etc/resolv.conf in a Pod

Normal pod:
```
nameserver 10.96.0.10
search k8squest.svc.cluster.local svc.cluster.local cluster.local
options ndots:5
```

## Real-World Incident

A team needed to add a corporate DNS server for internal domain resolution. They changed `dnsPolicy: None` and listed only the corporate DNS server, forgetting CoreDNS. All Kubernetes service names stopped resolving.

**Fix:** Keep `dnsPolicy: ClusterFirst` and add the corporate DNS as a fallback in CoreDNS Corefile.

## Interview Questions

**Q: "How do you add custom DNS entries for all pods in a cluster?"**
**A:** Edit the CoreDNS ConfigMap in kube-system. Add a `hosts` plugin block or rewrite rules.

**Q: "What's ndots:5 and why does Kubernetes set it?"**
**A:** ndots:5 means if a hostname has fewer than 5 dots, the search domains are tried first. This allows `mysql` to resolve as `mysql.k8squest.svc.cluster.local` automatically.

## Commands

```bash
# Check CoreDNS IP
kubectl get svc kube-dns -n kube-system

# Check DNS from inside pod
kubectl exec custom-dns-pod -n k8squest -- cat /etc/resolv.conf
kubectl exec custom-dns-pod -n k8squest -- nslookup kubernetes.default
```
