#!/bin/bash
STATUS=$(kubectl get node node01 --no-headers 2>/dev/null | awk '{print $2}')
if [ "$STATUS" = "Ready" ]; then
  echo "PASS: node01 is Ready"
  exit 0
fi
echo "FAIL: node01 should be Ready after starting kubelet"
exit 1
