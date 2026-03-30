#!/bin/bash
STORAGE_LIMIT=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.containers[0].resources.limits.ephemeral-storage}' 2>/dev/null)
if [ -n "$STORAGE_LIMIT" ]; then
  echo "PASS: Pod has ephemeral-storage limit set"
  exit 0
fi
echo "FAIL: Set ephemeral-storage limits to prevent disk pressure evictions"
exit 1
