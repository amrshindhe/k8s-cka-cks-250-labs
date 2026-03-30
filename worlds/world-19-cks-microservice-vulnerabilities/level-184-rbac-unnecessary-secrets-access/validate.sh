#!/bin/bash
NAMES=$(kubectl get role app-role -n k8squest -o jsonpath='{.rules[0].resourceNames}' 2>/dev/null)
if echo "$NAMES" | grep -q "db-credentials"; then
  echo "PASS: Role restricted to specific secret 'db-credentials'"
  exit 0
fi
echo "FAIL: Add resourceNames: [db-credentials] to restrict access to specific secret"
exit 1
