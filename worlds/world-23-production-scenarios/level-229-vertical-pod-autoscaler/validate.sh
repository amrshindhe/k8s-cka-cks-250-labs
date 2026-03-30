#!/bin/bash
VPA=$(kubectl get vpa memory-app-vpa -n k8squest 2>/dev/null | grep memory-app-vpa)
if [ -n "$VPA" ]; then
  echo "PASS: VPA configured for memory-hungry-app"
  exit 0
fi
echo "FAIL: Create VPA to automatically manage memory limits"
exit 1
