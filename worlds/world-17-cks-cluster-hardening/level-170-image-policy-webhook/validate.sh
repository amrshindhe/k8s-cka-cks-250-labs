#!/bin/bash
PLUGIN=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep -i "ImagePolicyWebhook\|admission-control-config")
if [ -n "$PLUGIN" ]; then
  echo "PASS: ImagePolicyWebhook or admission config is configured"
  exit 0
fi
echo "FAIL: ImagePolicyWebhook requires external webhook server - review configuration"
exit 1
