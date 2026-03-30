#!/bin/bash
echo "Checking ServiceAccount and Pod..."
SA=$(kubectl get sa app-service-account -n k8squest -o jsonpath='{.metadata.name}' 2>/dev/null)
PHASE=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [[ "$SA" == "app-service-account" && "$PHASE" == "Running" ]]; then
  echo "✅ SA exists and pod is Running!"
  exit 0
else
  echo "❌ SA=$SA Phase=$PHASE"
  exit 1
fi
