#!/bin/bash
ARGOCD=$(kubectl get deployment argocd-server -n argocd 2>/dev/null | grep argocd-server)
APP=$(kubectl get application -n argocd 2>/dev/null | grep k8squest)
if [ -n "$ARGOCD" ] || [ -n "$APP" ]; then
  echo "PASS: ArgoCD is installed and/or Application configured"
  exit 0
fi
echo "FAIL: Install ArgoCD and create Application pointing to Git repo"
exit 1
