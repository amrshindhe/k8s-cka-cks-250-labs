#!/bin/bash
echo "Checking pod tolerations..."
EFFECTS=$(kubectl get pod tolerant-pod -n k8squest -o jsonpath='{.spec.tolerations[*].effect}' 2>/dev/null)
PHASE=$(kubectl get pod tolerant-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if echo "$EFFECTS" | grep -q "NoExecute"; then
  echo "✅ Pod has NoExecute toleration. Phase=$PHASE Effects=$EFFECTS"
  exit 0
else
  echo "❌ No NoExecute toleration found. Effects=$EFFECTS Phase=$PHASE"
  exit 1
fi
