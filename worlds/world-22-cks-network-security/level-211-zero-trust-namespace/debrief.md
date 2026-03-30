## Level 211: Zero-Trust Networking

Zero-trust baseline:
1. Default-deny all ingress+egress
2. Allow DNS (UDP/TCP 53 to kube-system) - always needed
3. Add explicit allows for each required communication

Without the DNS allow rule, pods can't resolve service names even if other traffic is allowed. DNS is the most commonly forgotten allow rule.