#!/bin/bash
V1=$(kubectl get deployment api-v1 -n k8squest -o jsonpath='{.spec.replicas}' 2>/dev/null)
V2=$(kubectl get deployment api-v2 -n k8squest -o jsonpath='{.spec.replicas}' 2>/dev/null)
if [ "$V1" = "9" ] && [ "$V2" = "1" ]; then
  echo "PASS: 9 v1 replicas + 1 v2 canary = 10% canary traffic"
  exit 0
fi
echo "FAIL: Set api-v1 to 9 replicas and api-v2 to 1 replica for 10% canary"
exit 1
