#!/bin/bash
# Check if any operator is installed
OPS=$(kubectl get crd 2>/dev/null | grep -E "postgresql|mysql|redis|kafka" | head -3)
if [ -n "$OPS" ]; then
  echo "PASS: Database Operator CRD found: $OPS"
  exit 0
fi
echo "FAIL: Install a database operator (CloudNativePG, MySQL Operator, etc.)"
exit 1
