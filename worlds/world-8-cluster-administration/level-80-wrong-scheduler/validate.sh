#!/bin/bash
echo "Checking pod scheduler..."
SCHED=$(kubectl get pod custom-scheduled-pod -n k8squest -o jsonpath='{.spec.schedulerName}' 2>/dev/null)
PHASE=$(kubectl get pod custom-scheduled-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [[ "$PHASE" == "Running" ]]; then
  echo "✅ Pod Running with scheduler=$SCHED"
  exit 0
else
  echo "❌ Pod phase=$PHASE scheduler=$SCHED"
  kubectl describe pod custom-scheduled-pod -n k8squest | tail -10
  exit 1
fi
