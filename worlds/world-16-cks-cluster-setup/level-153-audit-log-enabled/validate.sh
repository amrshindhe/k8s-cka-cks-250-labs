#!/bin/bash
AUDIT=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep audit-log-path)
if [ -n "$AUDIT" ]; then
  echo "PASS: Audit logging is configured"
  exit 0
fi
echo "FAIL: Add --audit-log-path and --audit-policy-file to kube-apiserver"
exit 1
