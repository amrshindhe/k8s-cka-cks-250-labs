#!/bin/bash
# Check audit policy for secrets level
LEVEL=$(grep -A3 "secrets" /etc/kubernetes/audit-policy.yaml 2>/dev/null | grep level | awk '{print $2}')
if [ "$LEVEL" = "RequestResponse" ]; then
  echo "PASS: Secrets audit level is RequestResponse"
  exit 0
fi
echo "FAIL: Secrets should use RequestResponse audit level"
exit 1
