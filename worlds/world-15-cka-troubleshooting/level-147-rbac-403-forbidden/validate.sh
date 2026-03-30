#!/bin/bash
RB=$(kubectl get rolebinding config-reader-binding -n k8squest 2>/dev/null | grep config-reader-binding)
if [ -n "$RB" ]; then
  echo "PASS: RoleBinding exists for config-reader-sa"
  exit 0
fi
echo "FAIL: Create Role and RoleBinding for config-reader-sa to access ConfigMaps"
exit 1
