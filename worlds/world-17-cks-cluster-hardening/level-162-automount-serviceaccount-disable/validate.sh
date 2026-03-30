#!/bin/bash
AMSAT=$(kubectl get pod web-frontend -n k8squest -o jsonpath='{.spec.automountServiceAccountToken}' 2>/dev/null)
if [ "$AMSAT" = "false" ]; then
  echo "PASS: automountServiceAccountToken is disabled"
  exit 0
fi
echo "FAIL: Set automountServiceAccountToken: false for pods that don't need API access"
exit 1
