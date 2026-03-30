#!/bin/bash
PC=$(kubectl get deployment critical-monitor -n k8squest -o jsonpath='{.spec.template.spec.priorityClassName}' 2>/dev/null)
if [ -n "$PC" ] && [ "$PC" != "null" ]; then
  echo "PASS: Deployment uses PriorityClass: $PC"
  exit 0
fi
echo "FAIL: Create PriorityClass and set priorityClassName in deployment"
exit 1
