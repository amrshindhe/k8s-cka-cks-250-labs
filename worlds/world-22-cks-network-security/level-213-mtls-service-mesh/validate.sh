#!/bin/bash
MODE=$(kubectl get peerauthentication default -n k8squest -o jsonpath='{.spec.mtls.mode}' 2>/dev/null)
if [ "$MODE" = "STRICT" ]; then
  echo "PASS: mTLS is STRICT - all traffic encrypted"
  exit 0
fi
echo "FAIL: Change mTLS mode from PERMISSIVE to STRICT"
exit 1
