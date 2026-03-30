#!/bin/bash
AFFINITY=$(kubectl get deployment frontend -n k8squest -o jsonpath='{.spec.template.spec.affinity.podAffinity.requiredDuringSchedulingIgnoredDuringExecution}' 2>/dev/null)
if [ -n "$AFFINITY" ] && [ "$AFFINITY" != "null" ]; then
  echo "PASS: Pod affinity is required (not preferred)"
  exit 0
fi
echo "FAIL: Use requiredDuringSchedulingIgnoredDuringExecution for mandatory co-location"
exit 1
