#!/bin/bash
STRATEGY=$(kubectl get deployment api-server -n k8squest -o jsonpath='{.spec.strategy.type}' 2>/dev/null)
if [ "$STRATEGY" = "RollingUpdate" ]; then
  echo "PASS: Deployment uses RollingUpdate strategy"
  exit 0
fi
echo "FAIL: Deployment should use RollingUpdate, not $STRATEGY"
exit 1
