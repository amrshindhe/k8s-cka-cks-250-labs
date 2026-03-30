#!/bin/bash
echo "🔍 Checking lifecycle hook..."
READY=$(kubectl get deploy hook-demo -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ -z "$READY" ]]; then echo "❌ Deployment not found"; exit 1; fi
if [[ "$READY" -ge 1 ]]; then
  echo "✅ Deployment has $READY ready pod(s) — PostStart hook succeeded!"
  exit 0
else
  echo "❌ Deployment readyReplicas=$READY"
  kubectl get pods -n k8squest -l app=hook-demo
  exit 1
fi
