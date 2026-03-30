#!/bin/bash
POLICY=$(cat /etc/kubernetes/audit-policy.yaml 2>/dev/null)
if echo "$POLICY" | grep -q "RequestResponse" && echo "$POLICY" | grep -q "secrets"; then
  echo "PASS: Audit policy captures secret access at RequestResponse level"
  exit 0
fi
echo "FAIL: Create CKS-compliant audit policy with RequestResponse for secrets"
exit 1
