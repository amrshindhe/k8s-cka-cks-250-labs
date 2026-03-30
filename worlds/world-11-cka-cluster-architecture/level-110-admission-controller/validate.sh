#!/bin/bash
PLUGINS=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep admission)
if echo "$PLUGINS" | grep -q "LimitRanger"; then
  echo "PASS: LimitRanger admission controller is enabled"
  exit 0
fi
echo "FAIL: LimitRanger must be in --enable-admission-plugins"
exit 1
