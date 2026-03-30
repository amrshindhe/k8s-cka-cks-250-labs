#!/bin/bash
echo "Checking pod scheduling..."
PHASE=$(kubectl get pod ssd-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
NS=$(kubectl get pod ssd-pod -n k8squest -o jsonpath='{.spec.nodeSelector}' 2>/dev/null)
if [[ "$PHASE" == "Running" ]]; then
  echo "✅ Pod is Running! nodeSelector=$NS"
  exit 0
else
  echo "❌ Pod phase=$PHASE nodeSelector=$NS"
  kubectl describe pod ssd-pod -n k8squest | grep -A5 Events
  exit 1
fi
