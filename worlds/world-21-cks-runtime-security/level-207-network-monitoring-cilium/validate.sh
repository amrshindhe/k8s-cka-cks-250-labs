#!/bin/bash
CILIUM=$(kubectl get pod -n kube-system -l k8s-app=cilium --no-headers 2>/dev/null | head -1)
if [ -n "$CILIUM" ]; then
  echo "PASS: Cilium is installed for network monitoring"
  exit 0
fi
echo "FAIL: Install Cilium + Hubble for network flow visibility"
exit 1
