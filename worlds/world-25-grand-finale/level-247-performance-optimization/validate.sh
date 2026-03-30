#!/bin/bash
CPU=$(kubectl get deployment web-fleet -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
HPA=$(kubectl get hpa web-hpa -n k8squest 2>/dev/null | grep web-hpa)
CPU_NUM=$(echo "${CPU:-4000}" | tr -d 'm')
if [ "${CPU_NUM:-4000}" -le 500 ] && [ -n "$HPA" ]; then
  echo "PASS: Resources right-sized and HPA configured"
  exit 0
fi
echo "FAIL: Reduce CPU from 4 cores to 100m and add HPA"
exit 1
