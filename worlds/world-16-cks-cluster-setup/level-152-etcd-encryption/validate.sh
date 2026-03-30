#!/bin/bash
ENC=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep encryption-provider-config)
if [ -n "$ENC" ]; then
  echo "PASS: Encryption provider config is set"
  exit 0
fi
echo "FAIL: Add --encryption-provider-config to kube-apiserver"
exit 1
