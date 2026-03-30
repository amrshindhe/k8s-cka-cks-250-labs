#!/bin/bash
REPLICAS=$(kubectl get deployment critical-service -n k8squest -o jsonpath='{.spec.replicas}' 2>/dev/null)
MIN=$(kubectl get pdb critical-pdb -n k8squest -o jsonpath='{.spec.minAvailable}' 2>/dev/null)
if [ "${REPLICAS:-1}" -ge 2 ] || [ "$MIN" = "0" ]; then
  echo "PASS: Node drain can proceed (replicas >= 2 OR PDB minAvailable: 0)"
  exit 0
fi
echo "FAIL: Scale to 2 replicas first, or set PDB minAvailable: 0 temporarily"
exit 1
