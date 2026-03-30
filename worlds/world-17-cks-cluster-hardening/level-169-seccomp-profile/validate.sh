#!/bin/bash
SECCOMP=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
if [ "$SECCOMP" = "RuntimeDefault" ] || [ "$SECCOMP" = "Localhost" ]; then
  echo "PASS: Seccomp profile is configured: $SECCOMP"
  exit 0
fi
echo "FAIL: Set securityContext.seccompProfile.type: RuntimeDefault"
exit 1
