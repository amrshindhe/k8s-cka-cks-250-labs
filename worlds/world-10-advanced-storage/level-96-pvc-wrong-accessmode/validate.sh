#!/bin/bash
MODE=$(kubectl get pvc shared-pvc -n k8squest -o jsonpath='{.spec.accessModes[0]}' 2>/dev/null)
if [ "$MODE" = "ReadWriteMany" ]; then
  echo "PASS: PVC accessMode is ReadWriteMany"
  exit 0
fi
echo "FAIL: PVC accessMode should be ReadWriteMany, got: $MODE"
exit 1
