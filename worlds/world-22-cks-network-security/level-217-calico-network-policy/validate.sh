#!/bin/bash
CNI=$(kubectl get pod -n kube-system -l k8s-app=calico-node --no-headers 2>/dev/null | head -1)
CILIUM=$(kubectl get pod -n kube-system -l k8s-app=cilium --no-headers 2>/dev/null | head -1)
if [ -n "$CNI" ] || [ -n "$CILIUM" ]; then
  echo "PASS: NetworkPolicy-capable CNI is installed (Calico or Cilium)"
  exit 0
fi
echo "FAIL: Flannel doesn't enforce NetworkPolicies. Install Calico or Cilium."
exit 1
