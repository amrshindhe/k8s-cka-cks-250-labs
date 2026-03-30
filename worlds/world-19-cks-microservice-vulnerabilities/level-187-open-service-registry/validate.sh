#!/bin/bash
IPS=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.imagePullSecrets}' 2>/dev/null)
if [ -n "$IPS" ] && [ "$IPS" != "null" ]; then
  echo "PASS: Pod has imagePullSecrets for registry authentication"
  exit 0
fi
echo "FAIL: Add imagePullSecrets to authenticate to the internal registry"
exit 1
