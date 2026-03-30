#!/bin/bash
MIN=$(kubectl get pdb web-pdb -n k8squest -o jsonpath='{.spec.minAvailable}' 2>/dev/null)
if [ "$MIN" != "100%" ]; then
  echo "PASS: PDB allows some disruption (minAvailable: $MIN)"
  exit 0
fi
echo "FAIL: PDB with minAvailable: 100% blocks all rolling updates"
exit 1
