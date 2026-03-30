#!/bin/bash
PLUGINS=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep enable-admission)
if echo "$PLUGINS" | grep -q "NodeRestriction"; then
  echo "PASS: NodeRestriction admission plugin is enabled"
  exit 0
fi
echo "FAIL: Add NodeRestriction to --enable-admission-plugins"
exit 1
