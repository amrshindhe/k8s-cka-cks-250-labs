#!/bin/bash
VCT=$(kubectl get statefulset db-cluster -n k8squest -o jsonpath='{.spec.volumeClaimTemplates}' 2>/dev/null)
if [ -n "$VCT" ] && [ "$VCT" != "null" ]; then
  echo "PASS: StatefulSet has volumeClaimTemplates"
  exit 0
fi
echo "FAIL: StatefulSet needs volumeClaimTemplates for per-pod storage"
exit 1
