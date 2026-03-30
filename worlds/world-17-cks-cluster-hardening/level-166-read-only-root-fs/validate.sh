#!/bin/bash
ROFS=$(kubectl get pod secure-app -n k8squest -o jsonpath='{.spec.containers[0].securityContext.readOnlyRootFilesystem}' 2>/dev/null)
if [ "$ROFS" = "true" ]; then
  echo "PASS: readOnlyRootFilesystem is enabled"
  exit 0
fi
echo "FAIL: Set readOnlyRootFilesystem: true and mount emptyDirs for writable paths"
exit 1
