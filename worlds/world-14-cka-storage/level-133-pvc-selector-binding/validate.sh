#!/bin/bash
SELECTOR=$(kubectl get pvc app-pvc -n k8squest -o jsonpath='{.spec.selector}' 2>/dev/null)
if [ -n "$SELECTOR" ] && [ "$SELECTOR" != "null" ]; then
  echo "PASS: PVC has selector to bind to specific PV"
  exit 0
fi
echo "FAIL: Add selector matchLabels type: fast-ssd to PVC"
exit 1
