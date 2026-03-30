#!/bin/bash
MEDIUM=$(kubectl get pod cache-pod -n k8squest -o jsonpath='{.spec.volumes[0].emptyDir.medium}' 2>/dev/null)
if [ -z "$MEDIUM" ] || [ "$MEDIUM" = "null" ]; then
  echo "PASS: emptyDir uses disk (not memory)"
  exit 0
fi
echo "FAIL: emptyDir medium should not be 'Memory' - it consumes RAM"
exit 1
