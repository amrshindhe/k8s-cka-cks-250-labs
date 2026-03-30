#!/bin/bash
echo "Checking readiness probe port..."
RPORT=$(kubectl get deploy ready-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].readinessProbe.httpGet.port}' 2>/dev/null)
READY=$(kubectl get deploy ready-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ "$RPORT" == "80" && "$READY" -ge 2 ]]; then
  echo "✅ Readiness probe port=$RPORT, $READY pods ready!"
  exit 0
else
  echo "❌ Readiness probe port=$RPORT, readyReplicas=$READY"
  exit 1
fi
