#!/bin/bash
POLICY=$(kubectl get pv data-pv -o jsonpath='{.spec.persistentVolumeReclaimPolicy}' 2>/dev/null)
if [ "$POLICY" = "Retain" ]; then
  echo "PASS: PV reclaimPolicy is Retain"
  exit 0
fi
echo "FAIL: PV reclaimPolicy should be Retain, got: $POLICY"
exit 1
