#!/bin/bash
ANON=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep anonymous-auth | awk -F= '{print $2}')
if [ "$ANON" = "false" ] || [ -z "$ANON" ]; then
  echo "PASS: Anonymous auth is disabled"
  exit 0
fi
echo "FAIL: Set --anonymous-auth=false in kube-apiserver manifest"
exit 1
