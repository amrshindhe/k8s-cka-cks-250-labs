#!/bin/bash
echo "🔍 Checking topology spread..."
READY=$(kubectl get deploy ha-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ -z "$READY" ]]; then echo "❌ Deployment not found"; exit 1; fi
if [[ "$READY" -ge 4 ]]; then
  echo "✅ All $READY pods are running!"
  exit 0
else
  echo "❌ Only $READY/4 pods ready"
  kubectl get pods -n k8squest -l app=ha-app -o wide
  exit 1
fi
