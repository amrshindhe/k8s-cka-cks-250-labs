#!/bin/bash
BLUE=$(kubectl get deployment web-app-blue -n k8squest 2>/dev/null | grep web-app-blue)
GREEN=$(kubectl get deployment web-app-green -n k8squest 2>/dev/null | grep web-app-green)
if [ -n "$BLUE" ] && [ -n "$GREEN" ]; then
  echo "PASS: Blue-green deployments exist"
  exit 0
fi
echo "FAIL: Create web-app-blue and web-app-green deployments with version labels"
exit 1
