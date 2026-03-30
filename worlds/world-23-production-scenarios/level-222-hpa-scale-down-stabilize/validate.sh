#!/bin/bash
WINDOW=$(kubectl get hpa api-hpa -n k8squest -o jsonpath='{.spec.behavior.scaleDown.stabilizationWindowSeconds}' 2>/dev/null)
if [ -n "$WINDOW" ] && [ "$WINDOW" -ge 60 ]; then
  echo "PASS: Scale-down stabilization window is $WINDOW seconds"
  exit 0
fi
echo "FAIL: Set scaleDown.stabilizationWindowSeconds to 300 (5 minutes)"
exit 1
