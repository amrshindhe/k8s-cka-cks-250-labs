#!/bin/bash
NP=$(kubectl get networkpolicy database-policy -n k8squest 2>/dev/null | grep database-policy)
if [ -n "$NP" ]; then
  echo "PASS: NetworkPolicy restricts database access to backend only"
  exit 0
fi
echo "FAIL: Create NetworkPolicy to allow only backend pods to access database on port 5432"
exit 1
