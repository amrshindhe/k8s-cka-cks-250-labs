#!/bin/bash
READY=$(kubectl get deployment web-api -n k8squest -o jsonpath='{.spec.template.spec.containers[0].readinessProbe}' 2>/dev/null)
if [ -n "$READY" ] && [ "$READY" != "null" ]; then
  echo "PASS: Readiness probe configured"
  exit 0
fi
echo "FAIL: Add readinessProbe to ensure rolling updates stop on unhealthy pods"
exit 1
