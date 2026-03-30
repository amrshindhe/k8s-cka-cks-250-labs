#!/bin/bash
CPU_REQ=$(kubectl get pod heavy-pod -n k8squest -o jsonpath='{.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
if echo "$CPU_REQ" | grep -q "m\|^[0-9]$"; then
  NUMERIC=$(echo "$CPU_REQ" | tr -d 'm')
  if [ "$NUMERIC" -le 1000 ] 2>/dev/null; then
    echo "PASS: CPU request is reasonable ($CPU_REQ)"
    exit 0
  fi
fi
echo "FAIL: CPU request is too high. Use 100m instead of 100 cores."
exit 1
