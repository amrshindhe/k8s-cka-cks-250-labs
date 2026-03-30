#!/bin/bash
echo "Checking pod finalizers..."
FINALIZERS=$(kubectl get pod stuck-pod -n k8squest -o jsonpath='{.metadata.finalizers}' 2>/dev/null)
PHASE=$(kubectl get pod stuck-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [[ -z "$FINALIZERS" ]]; then
  echo "✅ No finalizers on pod. Phase=$PHASE"
  exit 0
else
  echo "❌ Pod has finalizers: $FINALIZERS (phase=$PHASE)"
  echo "Fix: kubectl patch pod stuck-pod -n k8squest -p '{"metadata":{"finalizers":[]}}' --type=merge"
  exit 1
fi
