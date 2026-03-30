#!/bin/bash
PHASE=$(kubectl get pod app-with-init -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
INIT_STATE=$(kubectl get pod app-with-init -n k8squest -o jsonpath='{.status.initContainerStatuses[0].state.terminated.exitCode}' 2>/dev/null)
if [ "$PHASE" = "Running" ] || [ "$INIT_STATE" = "0" ]; then
  echo "PASS: Init container succeeded and main container is running"
  exit 0
fi
echo "FAIL: Init container must exit 0 before main container starts"
exit 1
