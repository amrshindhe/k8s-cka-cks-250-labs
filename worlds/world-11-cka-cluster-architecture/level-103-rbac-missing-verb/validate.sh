#!/bin/bash
VERBS=$(kubectl get role pod-reader -n k8squest -o jsonpath='{.rules[0].verbs}' 2>/dev/null)
if echo "$VERBS" | grep -q "list"; then
  echo "PASS: Role includes list verb"
  exit 0
fi
echo "FAIL: Role pod-reader needs list verb in addition to get"
exit 1
