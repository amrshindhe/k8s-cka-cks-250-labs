#!/bin/bash
ARGOCD=$(kubectl get deployment argocd-server -n argocd 2>/dev/null | grep argocd-server)
if [ -n "$ARGOCD" ]; then
  echo "PASS: ArgoCD available for multi-cluster management"
  exit 0
fi
echo "FAIL: Multi-cluster requires ArgoCD ApplicationSet or KubeFed"
exit 1
