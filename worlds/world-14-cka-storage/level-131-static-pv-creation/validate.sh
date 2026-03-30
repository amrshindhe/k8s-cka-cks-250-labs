#!/bin/bash
PV=$(kubectl get pv app-pv -o jsonpath='{.status.phase}' 2>/dev/null)
PVC=$(kubectl get pvc app-pvc -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [ "$PVC" = "Bound" ]; then
  echo "PASS: PVC is Bound to PV"
  exit 0
fi
echo "FAIL: Create a PV that matches PVC requirements (1Gi, RWO, storageClassName: '')"
exit 1
