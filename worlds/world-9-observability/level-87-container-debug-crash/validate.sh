#!/bin/bash
echo "Checking pod status..."
PHASE=$(kubectl get pod crash-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
RESTARTS=$(kubectl get pod crash-pod -n k8squest -o jsonpath='{.status.containerStatuses[0].restartCount}' 2>/dev/null)
if [[ "$PHASE" == "Running" && "${RESTARTS:-0}" -eq 0 ]]; then
  echo "✅ Pod is Running with 0 restarts!"
  exit 0
else
  echo "❌ Pod phase=$PHASE restarts=$RESTARTS"
  kubectl logs crash-pod -n k8squest 2>/dev/null || true
  exit 1
fi
