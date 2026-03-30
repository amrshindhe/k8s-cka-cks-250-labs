#!/bin/bash
RU=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.runAsUser}' 2>/dev/null)
if [ -n "$RU" ] && [ "$RU" != "0" ]; then
  echo "PASS: Pod runs as non-root user $RU"
  exit 0
fi
echo "FAIL: Set runAsUser to a non-zero UID (e.g., 101 for nginx:unprivileged)"
exit 1
