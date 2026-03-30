#!/bin/bash
IMG1=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null)
IMG2=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[1].image}' 2>/dev/null)
LATEST=0
echo "$IMG1" | grep -q ":latest\|^[^:]*$" && LATEST=$((LATEST+1))
echo "$IMG2" | grep -q ":latest\|^[^:]*$" && LATEST=$((LATEST+1))
if [ "$LATEST" -eq 0 ]; then
  echo "PASS: All images use specific version tags"
  exit 0
fi
echo "FAIL: Replace :latest and untagged images with specific versions"
exit 1
