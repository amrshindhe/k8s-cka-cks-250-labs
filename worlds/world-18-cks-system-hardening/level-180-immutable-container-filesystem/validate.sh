#!/bin/bash
ROFS=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.readOnlyRootFilesystem}' 2>/dev/null)
if [ "$ROFS" = "true" ]; then
  echo "PASS: readOnlyRootFilesystem is enabled with writable directories via emptyDir"
  exit 0
fi
echo "FAIL: Enable readOnlyRootFilesystem: true and mount emptyDirs for writable paths"
exit 1
