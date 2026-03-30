## Level 235: Cluster Upgrade with kubeadm

Upgrade rules:
- Can only upgrade one minor version at a time (1.27 -> 1.28 -> 1.29)
- Control plane first, then workers
- Upgrade kubeadm before running upgrade apply
- Drain before upgrading kubelet

Kubelet version can be N-2 of API server (skew policy). After upgrade, verify all nodes are Ready with correct version.