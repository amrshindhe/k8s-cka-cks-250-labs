#!/bin/bash
TYPE=$(kubectl get pod restricted-app -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
if [ "$TYPE" = "Localhost" ]; then
  echo "PASS: Custom localhost seccomp profile is applied"
  exit 0
fi
echo "FAIL: Set seccompProfile.type: Localhost with localhostProfile path"
exit 1
