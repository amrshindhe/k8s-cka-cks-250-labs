#!/bin/bash
FSGROUP=$(kubectl get pod writer-pod -n k8squest -o jsonpath='{.spec.securityContext.fsGroup}' 2>/dev/null)
if [ "$FSGROUP" = "1000" ]; then
  echo "PASS: fsGroup is set to 1000"
  exit 0
fi
echo "FAIL: Pod securityContext.fsGroup should be 1000"
exit 1
