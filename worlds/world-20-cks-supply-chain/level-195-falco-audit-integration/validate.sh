#!/bin/bash
FALCO_WEB=$(kubectl get configmap -n falco -l app=falco 2>/dev/null | grep falco)
WEBHOOK=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep audit-webhook)
if [ -n "$WEBHOOK" ] || [ -n "$FALCO_WEB" ]; then
  echo "PASS: Falco audit integration configured"
  exit 0
fi
echo "FAIL: Configure kube-apiserver audit webhook to send events to Falco"
exit 1
