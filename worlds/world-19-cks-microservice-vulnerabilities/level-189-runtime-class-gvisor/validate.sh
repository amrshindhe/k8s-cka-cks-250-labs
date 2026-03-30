#!/bin/bash
RC=$(kubectl get pod sensitive-app -n k8squest -o jsonpath='{.spec.runtimeClassName}' 2>/dev/null)
if [ -n "$RC" ] && [ "$RC" != "null" ]; then
  echo "PASS: Pod uses RuntimeClass: $RC"
  exit 0
fi
echo "FAIL: Add runtimeClassName: gvisor to use sandboxed container runtime"
exit 1
