## Level 109: kube-proxy Missing

kube-proxy runs on every node and maintains network rules (iptables/IPVS) that implement Kubernetes Services. Without it:
- Service ClusterIPs don't route to pods
- NodePort services stop working
- LoadBalancer services fail

It's deployed as a DaemonSet so it runs on every node automatically.