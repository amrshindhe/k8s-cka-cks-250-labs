#!/bin/bash
echo "🔍 Checking pod init container volume sharing..."
PHASE=$(kubectl get pod app-with-init -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [[ -z "$PHASE" ]]; then echo "❌ Pod not found"; exit 1; fi
VOLS=$(kubectl get pod app-with-init -n k8squest -o jsonpath='{.spec.volumes}' 2>/dev/null)
if [[ "$PHASE" == "Running" && -n "$VOLS" ]]; then
  echo "✅ Pod is Running with shared volumes configured!"
  exit 0
else
  echo "❌ Pod phase=$PHASE volumes=$VOLS"
  kubectl describe pod app-with-init -n k8squest | tail -20
  exit 1
fi
