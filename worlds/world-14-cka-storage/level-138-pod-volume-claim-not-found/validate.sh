#!/bin/bash
PVC=$(kubectl get pvc missing-pvc -n k8squest 2>/dev/null | grep missing-pvc)
if [ -n "$PVC" ]; then
  echo "PASS: PVC missing-pvc exists"
  exit 0
fi
echo "FAIL: Create PVC 'missing-pvc' in k8squest namespace"
exit 1
