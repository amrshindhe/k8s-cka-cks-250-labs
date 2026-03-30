#!/bin/bash
IPS=$(kubectl get pod private-app -n k8squest -o jsonpath='{.spec.imagePullSecrets}' 2>/dev/null)
if [ -n "$IPS" ] && [ "$IPS" != "null" ]; then
  echo "PASS: Pod has imagePullSecrets configured"
  exit 0
fi
echo "FAIL: Add imagePullSecrets to the pod spec"
exit 1
