#!/bin/bash
STATUS=$(kubectl get pod app-crash -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
RESTARTS=$(kubectl get pod app-crash -n k8squest -o jsonpath='{.status.containerStatuses[0].restartCount}' 2>/dev/null)
if [ "$STATUS" = "Running" ] && [ "${RESTARTS:-0}" -lt 3 ]; then
  echo "PASS: Pod is Running without excessive restarts"
  exit 0
fi
echo "FAIL: Pod should be Running. Remove custom command to use default nginx command."
exit 1
