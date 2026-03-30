#!/bin/bash
UNSAFE=$(kubectl get pod high-performance-app -n k8squest -o jsonpath='{.spec.securityContext.sysctls}' 2>/dev/null | grep -c "kernel.msg\|kernel.sem" || echo 0)
if [ "$UNSAFE" -eq 0 ]; then
  echo "PASS: No unsafe node-level sysctls"
  exit 0
fi
echo "FAIL: Remove unsafe sysctls (kernel.msgmax, kernel.sem) - use only namespace-scoped ones"
exit 1
