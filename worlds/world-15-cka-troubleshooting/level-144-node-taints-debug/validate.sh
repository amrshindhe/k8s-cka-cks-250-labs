#!/bin/bash
TAINTED=$(kubectl get nodes -o jsonpath='{range .items[*]}{.spec.taints[*].key}{" "}{end}' 2>/dev/null | grep -c "maintenance" || echo 0)
if [ "$TAINTED" -eq 0 ]; then
  echo "PASS: No maintenance taint on nodes"
  exit 0
fi
echo "FAIL: Remove maintenance taint: kubectl taint nodes --all maintenance=true:NoSchedule-"
exit 1
