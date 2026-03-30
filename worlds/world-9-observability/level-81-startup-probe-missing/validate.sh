#!/bin/bash
echo "Checking deployment probes..."
HAS_STARTUP=$(kubectl get deploy slow-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].startupProbe}' 2>/dev/null)
READY=$(kubectl get deploy slow-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ -n "$HAS_STARTUP" && "$READY" -ge 1 ]]; then
  echo "✅ startupProbe configured and deployment is ready!"
  exit 0
else
  echo "❌ startupProbe=$HAS_STARTUP readyReplicas=$READY"
  exit 1
fi
