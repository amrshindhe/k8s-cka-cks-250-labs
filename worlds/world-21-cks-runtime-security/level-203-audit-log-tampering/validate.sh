#!/bin/bash
WEBHOOK=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep audit-webhook-config)
if [ -n "$WEBHOOK" ]; then
  echo "PASS: Audit webhook configured for remote log shipping"
  exit 0
fi
echo "FAIL: Configure audit webhook to ship logs to external SIEM for tamper protection"
exit 1
