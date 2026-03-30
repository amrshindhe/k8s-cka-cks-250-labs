#!/bin/bash
CAUSE=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.metadata.annotations.kubernetes\.io/change-cause}' 2>/dev/null)
if [ -n "$CAUSE" ]; then
  echo "PASS: Deployment has change-cause annotation: $CAUSE"
  exit 0
fi
echo "FAIL: Add kubernetes.io/change-cause annotation to track deployment history"
exit 1
