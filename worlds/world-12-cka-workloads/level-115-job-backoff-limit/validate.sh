#!/bin/bash
BL=$(kubectl get job data-processor -n k8squest -o jsonpath='{.spec.backoffLimit}' 2>/dev/null)
if [ "$BL" = "3" ]; then
  echo "PASS: Job backoffLimit is 3"
  exit 0
fi
echo "FAIL: Job should have backoffLimit: 3"
exit 1
