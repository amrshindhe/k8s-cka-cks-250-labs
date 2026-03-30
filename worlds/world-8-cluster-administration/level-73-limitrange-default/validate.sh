#!/bin/bash
echo "Checking pod and LimitRange..."
PHASE=$(kubectl get pod big-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
MEM=$(kubectl get pod big-pod -n k8squest -o jsonpath='{.spec.containers[0].resources.requests.memory}' 2>/dev/null)
if [[ "$PHASE" == "Running" ]]; then
  echo "✅ Pod Running with memory=$MEM"
  exit 0
else
  echo "❌ Pod phase=$PHASE memory=$MEM"
  kubectl describe pod big-pod -n k8squest | tail -15
  exit 1
fi
