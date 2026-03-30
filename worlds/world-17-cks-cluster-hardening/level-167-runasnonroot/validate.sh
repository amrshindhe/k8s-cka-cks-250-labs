#!/bin/bash
RNR=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.runAsNonRoot}' 2>/dev/null)
if [ "$RNR" = "true" ]; then
  echo "PASS: Pod runs as non-root"
  exit 0
fi
echo "FAIL: Set securityContext.runAsNonRoot: true and runAsUser: 1000"
exit 1
