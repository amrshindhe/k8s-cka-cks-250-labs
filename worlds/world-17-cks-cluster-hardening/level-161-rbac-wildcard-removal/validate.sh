#!/bin/bash
WILDCARD=$(kubectl get role overpermissive-role -n k8squest -o jsonpath='{.rules[0].verbs[0]}' 2>/dev/null)
if [ "$WILDCARD" = "*" ]; then
  echo "FAIL: Role still uses wildcard verbs. Replace with specific permissions."
  exit 1
fi
echo "PASS: Role uses specific verbs instead of wildcards"
exit 0
