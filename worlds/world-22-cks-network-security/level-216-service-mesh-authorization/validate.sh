#!/bin/bash
AP=$(kubectl get authorizationpolicy database-authz -n k8squest 2>/dev/null | grep database-authz)
if [ -n "$AP" ]; then
  echo "PASS: AuthorizationPolicy restricts database access"
  exit 0
fi
echo "FAIL: Create Istio AuthorizationPolicy to restrict who can call database"
exit 1
