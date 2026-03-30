#!/bin/bash
QUOTA=$(kubectl get resourcequota storage-quota -n k8squest -o jsonpath='{.spec.hard.requests\.storage}' 2>/dev/null)
if [ "$QUOTA" = "20Gi" ]; then
  echo "PASS: Storage quota increased to 20Gi"
  exit 0
fi
echo "FAIL: Storage quota should be increased to accommodate 10Gi PVC"
exit 1
