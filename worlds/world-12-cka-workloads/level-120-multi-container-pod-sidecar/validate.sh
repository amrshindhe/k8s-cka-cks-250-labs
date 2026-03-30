#!/bin/bash
SPN=$(kubectl get pod app-with-sidecar -n k8squest -o jsonpath='{.spec.shareProcessNamespace}' 2>/dev/null)
if [ "$SPN" = "true" ]; then
  echo "PASS: shareProcessNamespace is enabled"
  exit 0
fi
echo "FAIL: Set shareProcessNamespace: true so sidecar can see main container processes"
exit 1
