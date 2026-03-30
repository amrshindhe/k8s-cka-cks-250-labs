#!/bin/bash
STATUS=$(kubectl get node node01 -o jsonpath='{.status.conditions[?(@.type=="DiskPressure")].status}' 2>/dev/null)
if [ "$STATUS" = "False" ] || [ -z "$STATUS" ]; then
  echo "PASS: Node has no disk pressure"
  exit 0
fi
echo "FAIL: Clean up images: ssh node01 'crictl rmi --prune'"
exit 1
