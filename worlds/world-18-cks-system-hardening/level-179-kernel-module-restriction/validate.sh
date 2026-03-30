#!/bin/bash
CAPS=$(kubectl get pod system-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.capabilities.add}' 2>/dev/null)
if echo "$CAPS" | grep -q "SYS_MODULE\|SYS_ADMIN"; then
  echo "FAIL: Remove SYS_MODULE and SYS_ADMIN capabilities immediately"
  exit 1
fi
echo "PASS: Dangerous capabilities removed"
exit 0
