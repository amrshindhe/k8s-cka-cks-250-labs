#!/bin/bash
ETP=$(kubectl get service web-svc -n k8squest -o jsonpath='{.spec.externalTrafficPolicy}' 2>/dev/null)
if [ "$ETP" = "Local" ]; then
  echo "PASS: externalTrafficPolicy is Local (preserves source IP)"
  exit 0
fi
echo "FAIL: Set externalTrafficPolicy: Local to preserve client source IPs"
exit 1
