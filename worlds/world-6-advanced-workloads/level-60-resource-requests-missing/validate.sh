#!/bin/bash
echo "🔍 Checking HPA configuration..."
REQUESTS=$(kubectl get deploy scalable-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
HPA=$(kubectl get hpa scalable-app-hpa -n k8squest -o jsonpath='{.metadata.name}' 2>/dev/null)
if [[ -z "$REQUESTS" ]]; then
  echo "❌ No CPU requests set on deployment"
  exit 1
fi
if [[ -z "$HPA" ]]; then
  echo "❌ HPA not found"
  exit 1
fi
echo "✅ CPU requests=$REQUESTS, HPA exists"
echo "HPA status:"
kubectl get hpa scalable-app-hpa -n k8squest
exit 0
