#!/bin/bash
echo "Checking Secret and Deployment..."
SECRET=$(kubectl get secret app-credentials -n k8squest -o jsonpath='{.type}' 2>/dev/null)
READY=$(kubectl get deploy secure-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ -n "$SECRET" && "$READY" -ge 1 ]]; then
  echo "✅ Secret type=$SECRET, Deployment ready=$READY"
  exit 0
else
  echo "❌ Secret=$SECRET DeploymentReady=$READY"
  exit 1
fi
