#!/bin/bash
# Check if namespace has PSA labels (new way)
PSA=$(kubectl get namespace production -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}' 2>/dev/null)
# Check if PSP API still exists (old way)
PSP=$(kubectl get psp 2>/dev/null | grep restricted-psp)
if [ -n "$PSA" ]; then
  echo "PASS: Namespace uses PSA instead of deprecated PSP"
  exit 0
fi
echo "FAIL: Migrate from PodSecurityPolicy to Pod Security Admission labels"
exit 1
