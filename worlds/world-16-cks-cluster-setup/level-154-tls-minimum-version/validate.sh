#!/bin/bash
TLS=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep tls-min-version)
if echo "$TLS" | grep -q "TLS12\|TLS13"; then
  echo "PASS: TLS minimum version is set to TLS 1.2 or higher"
  exit 0
fi
echo "FAIL: Add --tls-min-version=VersionTLS12 to kube-apiserver"
exit 1
