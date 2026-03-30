#!/bin/bash
DROP=$(kubectl get pod api-server-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.capabilities.drop[0]}' 2>/dev/null)
if [ "$DROP" = "ALL" ]; then
  echo "PASS: All capabilities dropped (then selectively added)"
  exit 0
fi
echo "FAIL: Add capabilities.drop: [ALL] to drop all default capabilities"
exit 1
