#!/bin/bash
HPID=$(kubectl get pod monitor-pod -n k8squest -o jsonpath='{.spec.hostPID}' 2>/dev/null)
if [ "$HPID" != "true" ]; then
  echo "PASS: hostPID is disabled"
  exit 0
fi
echo "FAIL: Set hostPID: false to prevent container from accessing host processes"
exit 1
