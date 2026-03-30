## Level 217: CNI and NetworkPolicy Support

CNI plugins and NetworkPolicy support:
- **Flannel**: NO NetworkPolicy support
- **Calico**: YES - also supports GlobalNetworkPolicy
- **Cilium**: YES - also supports L7 policies
- **Weave Net**: YES
- **Canal**: Flannel + Calico = YES

For the CKA/CKS exam: always verify your CNI supports NetworkPolicy. kubeadm clusters often use Calico.