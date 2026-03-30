#!/bin/bash
EXPECTED=$(kubectl get pdb api-pdb -n k8squest -o jsonpath='{.status.expectedPods}' 2>/dev/null)
if [ "$EXPECTED" = "3" ]; then
  echo "PASS: PDB is protecting 3 pods (selector matches)"
  exit 0
fi
echo "FAIL: PDB selector doesn't match deployment pods (expectedPods should be 3)"
exit 1
