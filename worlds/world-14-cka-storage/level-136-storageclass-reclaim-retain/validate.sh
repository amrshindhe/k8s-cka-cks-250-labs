#!/bin/bash
POLICY=$(kubectl get storageclass production-storage -o jsonpath='{.reclaimPolicy}' 2>/dev/null)
if [ "$POLICY" = "Retain" ]; then
  echo "PASS: StorageClass reclaimPolicy is Retain"
  exit 0
fi
echo "FAIL: StorageClass reclaimPolicy should be Retain for production data"
exit 1
