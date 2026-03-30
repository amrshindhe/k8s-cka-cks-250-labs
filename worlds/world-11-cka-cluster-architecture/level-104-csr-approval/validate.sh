#!/bin/bash
STATUS=$(kubectl get csr dev-user-csr -o jsonpath='{.status.conditions[0].type}' 2>/dev/null)
if [ "$STATUS" = "Approved" ]; then
  echo "PASS: CSR is Approved"
  exit 0
fi
echo "FAIL: CSR dev-user-csr should be Approved. Run: kubectl certificate approve dev-user-csr"
exit 1
