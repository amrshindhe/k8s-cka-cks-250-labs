#!/bin/bash
APE=$(kubectl get pod secure-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.allowPrivilegeEscalation}' 2>/dev/null)
if [ "$APE" = "false" ]; then
  echo "PASS: Privilege escalation is disabled"
  exit 0
fi
echo "FAIL: Set allowPrivilegeEscalation: false in container securityContext"
exit 1
