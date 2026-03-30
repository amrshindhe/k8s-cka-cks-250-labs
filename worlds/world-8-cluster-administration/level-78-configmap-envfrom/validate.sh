#!/bin/bash
echo "Checking ConfigMap and Deployment..."
CM=$(kubectl get configmap app-config -n k8squest -o jsonpath='{.metadata.name}' 2>/dev/null)
READY=$(kubectl get deploy config-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ "$CM" == "app-config" && "$READY" -ge 1 ]]; then
  echo "✅ ConfigMap exists and deployment has $READY ready pod(s)!"
  exit 0
else
  echo "❌ ConfigMap=$CM DeploymentReady=$READY"
  exit 1
fi
