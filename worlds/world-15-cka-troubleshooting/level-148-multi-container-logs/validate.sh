#!/bin/bash
STATUS=$(kubectl get pod two-container-pod -n k8squest -o jsonpath='{.status.containerStatuses[1].state.running}' 2>/dev/null)
if [ -n "$STATUS" ] && [ "$STATUS" != "null" ]; then
  echo "PASS: Both containers are running"
  exit 0
fi
echo "FAIL: Fix sidecar container command to not exit with error"
exit 1
