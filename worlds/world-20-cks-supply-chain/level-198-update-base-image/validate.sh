#!/bin/bash
IMG=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null)
VERSION=$(echo "$IMG" | grep -oP '[\d]+\.[\d]+' | head -1)
if echo "$VERSION" | awk -F. '{if($1>1 || ($1==1 && $2>=25)) exit 0; exit 1}' 2>/dev/null; then
  echo "PASS: Using nginx 1.25+ with recent security patches"
  exit 0
fi
echo "FAIL: Update nginx:1.20 to nginx:1.25.3 for security patches"
exit 1
