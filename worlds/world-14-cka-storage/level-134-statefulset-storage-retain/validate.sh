#!/bin/bash
SS=$(kubectl get statefulset db -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [ -n "$SS" ] && [ "$SS" -gt 0 ]; then
  echo "PASS: StatefulSet db is running with ready replicas"
  exit 0
fi
echo "FAIL: Recreate StatefulSet db to re-attach existing PVCs"
exit 1
