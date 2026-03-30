#!/bin/bash
echo "🔍 Checking rolling update strategy..."
SURGE=$(kubectl get deploy web-app -n k8squest -o jsonpath='{.spec.strategy.rollingUpdate.maxSurge}' 2>/dev/null)
UNAVAIL=$(kubectl get deploy web-app -n k8squest -o jsonpath='{.spec.strategy.rollingUpdate.maxUnavailable}' 2>/dev/null)
READY=$(kubectl get deploy web-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ -z "$SURGE" ]]; then echo "❌ Deployment not found"; exit 1; fi
if [[ "$SURGE" != "0" || "$UNAVAIL" != "0" ]] && [[ "$READY" -ge 3 ]]; then
  echo "✅ Rolling update strategy is valid: maxSurge=$SURGE maxUnavailable=$UNAVAIL, ready=$READY"
  exit 0
else
  echo "❌ Strategy deadlocked: maxSurge=$SURGE maxUnavailable=$UNAVAIL (both cannot be 0)"
  exit 1
fi
