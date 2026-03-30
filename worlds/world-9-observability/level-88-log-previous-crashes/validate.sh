#!/bin/bash
echo "Checking deployment..."
READY=$(kubectl get deploy env-crash-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
MODE=$(kubectl get deploy env-crash-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].env[0].value}' 2>/dev/null)
if [[ "$READY" -ge 1 && "$MODE" != "crash" ]]; then
  echo "✅ Deployment ready. APP_MODE=$MODE"
  exit 0
else
  echo "❌ readyReplicas=$READY APP_MODE=$MODE"
  exit 1
fi
