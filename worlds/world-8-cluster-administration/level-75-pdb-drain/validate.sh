#!/bin/bash
echo "Checking PDB disruptions allowed..."
ALLOWED=$(kubectl get pdb critical-app-pdb -n k8squest -o jsonpath='{.status.disruptionsAllowed}' 2>/dev/null)
MIN=$(kubectl get pdb critical-app-pdb -n k8squest -o jsonpath='{.spec.minAvailable}' 2>/dev/null)
if [[ "$ALLOWED" -ge 1 ]]; then
  echo "✅ PDB allows $ALLOWED disruption(s). minAvailable=$MIN"
  exit 0
else
  echo "❌ PDB disruptionsAllowed=$ALLOWED (need >= 1 for drain)"
  kubectl get pdb -n k8squest
  exit 1
fi
