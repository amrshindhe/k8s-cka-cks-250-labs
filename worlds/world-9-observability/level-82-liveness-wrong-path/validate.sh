#!/bin/bash
echo "Checking liveness probe path..."
PATH_VAL=$(kubectl get deploy health-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].livenessProbe.httpGet.path}' 2>/dev/null)
RESTARTS=$(kubectl get pod -n k8squest -l app=health-app -o jsonpath='{.items[0].status.containerStatuses[0].restartCount}' 2>/dev/null)
READY=$(kubectl get deploy health-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [[ "$PATH_VAL" != *"does-not-exist"* && "$READY" -ge 1 ]]; then
  echo "✅ Liveness probe path=$PATH_VAL, deployment ready, restarts=$RESTARTS"
  exit 0
else
  echo "❌ Liveness probe path=$PATH_VAL ready=$READY restarts=$RESTARTS"
  exit 1
fi
