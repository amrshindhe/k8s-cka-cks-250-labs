#!/bin/bash
echo "🔍 Checking DaemonSet tolerations..."
DESIRED=$(kubectl get ds log-collector -n k8squest -o jsonpath='{.status.desiredNumberScheduled}' 2>/dev/null)
READY=$(kubectl get ds log-collector -n k8squest -o jsonpath='{.status.numberReady}' 2>/dev/null)
if [[ -z "$DESIRED" ]]; then echo "❌ DaemonSet not found"; exit 1; fi
if [[ "$DESIRED" -gt 0 && "$READY" == "$DESIRED" ]]; then
  echo "✅ DaemonSet running on all $READY nodes!"
  exit 0
else
  echo "❌ DaemonSet desired=$DESIRED ready=$READY"
  kubectl get pods -n k8squest -l app=log-collector -o wide
  exit 1
fi
