#!/bin/bash
IMG=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null)
if echo "$IMG" | grep -q "1.25\|1.26\|1.27"; then
  echo "PASS: Using newer nginx version with fewer known CVEs"
  exit 0
fi
echo "FAIL: Update nginx:1.21 to nginx:1.25.3 to reduce CVE exposure"
exit 1
