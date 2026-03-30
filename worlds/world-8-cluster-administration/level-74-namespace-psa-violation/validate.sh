#!/bin/bash
echo "Checking PSA compliance..."
PHASE=$(kubectl get pod psa-test -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
NONROOT=$(kubectl get pod psa-test -n k8squest -o jsonpath='{.spec.securityContext.runAsNonRoot}' 2>/dev/null)
if [[ "$PHASE" == "Running" && "$NONROOT" == "true" ]]; then
  echo "✅ Pod is Running and complies with restricted PSA policy"
  exit 0
else
  echo "❌ Pod phase=$PHASE runAsNonRoot=$NONROOT"
  kubectl describe pod psa-test -n k8squest | tail -15
  exit 1
fi
