#!/bin/bash
TYPE=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
if [ "$TYPE" = "RuntimeDefault" ] || [ "$TYPE" = "Localhost" ]; then
  echo "PASS: Seccomp profile type is $TYPE"
  exit 0
fi
echo "FAIL: Change seccompProfile.type from Unconfined to RuntimeDefault"
exit 1
