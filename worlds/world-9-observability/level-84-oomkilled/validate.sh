#!/bin/bash
echo "Checking memory limits..."
MEM_LIMIT=$(kubectl get deploy memory-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.limits.memory}' 2>/dev/null)
READY=$(kubectl get deploy memory-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ "$READY" -ge 1 ]]; then
  echo "✅ Deployment ready with memory limit=$MEM_LIMIT"
  exit 0
else
  REASON=$(kubectl get pod -n k8squest -l app=memory-app -o jsonpath='{.items[0].status.containerStatuses[0].lastState.terminated.reason}' 2>/dev/null)
  echo "❌ Deployment not ready. Last termination reason=$REASON"
  exit 1
fi
