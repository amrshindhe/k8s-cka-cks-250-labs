#!/bin/bash
CPU=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
MEM=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.requests.memory}' 2>/dev/null)
CPU_NUM=$(echo "$CPU" | tr -d 'm')
if [ -n "$CPU" ] && [ "${CPU_NUM:-2000}" -le 500 ]; then
  echo "PASS: CPU request is reasonable: $CPU"
  exit 0
fi
echo "FAIL: Reduce CPU from 2000m to 50m and memory from 4Gi to 64Mi"
exit 1
