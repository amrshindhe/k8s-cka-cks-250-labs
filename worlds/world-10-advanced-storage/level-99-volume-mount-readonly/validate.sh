#!/bin/bash
RO=$(kubectl get pod cache-pod -n k8squest -o jsonpath='{.spec.containers[0].volumeMounts[0].readOnly}' 2>/dev/null)
if [ "$RO" != "true" ]; then
  echo "PASS: Volume is not read-only"
  exit 0
fi
echo "FAIL: Volume should not be readOnly for a cache application"
exit 1
