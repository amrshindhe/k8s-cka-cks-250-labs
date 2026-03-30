## Level 125: NetworkPolicy and DNS

DNS uses port 53 (both UDP for queries, TCP for large responses). When you add egress NetworkPolicy, you must explicitly allow port 53 to CoreDNS in kube-system. Without it, all hostname resolution fails even if HTTP ports are allowed. This is a very common gotcha!