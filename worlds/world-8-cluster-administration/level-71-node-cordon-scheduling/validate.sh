#!/bin/bash
echo "Checking deployment pods..."
READY=$(kubectl get deploy web-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
NS=$(kubectl get deploy web-app -n k8squest -o jsonpath='{.spec.template.spec.nodeSelector}' 2>/dev/null)
if [[ "$READY" -ge 2 && -z "$NS" ]]; then
  echo "✅ Deployment ready=$READY, nodeSelector removed!"
  exit 0
else
  echo "❌ ready=$READY nodeSelector=$NS"
  exit 1
fi
