#!/bin/bash
IMG=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.containers[0].image}' 2>/dev/null)
if echo "$IMG" | grep -q "@sha256:"; then
  echo "PASS: Image pinned to SHA256 digest"
  exit 0
fi
echo "FAIL: Pin image to SHA256 digest format: image@sha256:<hash>"
exit 1
