#!/bin/bash
echo "Checking CPU limits..."
CPU_LIMIT=$(kubectl get deploy throttled-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.limits.cpu}' 2>/dev/null)
READY=$(kubectl get deploy throttled-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
# Parse millicores
MILLIS=$(echo "$CPU_LIMIT" | sed 's/m//')
if [[ "$READY" -ge 1 && "${MILLIS:-0}" -ge 100 ]]; then
  echo "✅ CPU limit=$CPU_LIMIT, deployment ready=$READY"
  exit 0
else
  echo "❌ CPU limit=$CPU_LIMIT (too low), ready=$READY"
  exit 1
fi
