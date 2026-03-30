#!/bin/bash
SC=$(kubectl get pvc app-pvc -n k8squest -o jsonpath='{.spec.storageClassName}' 2>/dev/null)
if [ "$SC" = "standard" ]; then
  echo "PASS: PVC uses existing StorageClass"
  exit 0
fi
echo "FAIL: PVC should use an existing StorageClass like 'standard'"
exit 1
