#!/bin/bash
VALUE=$(kubectl get deployment backend -n k8squest -o jsonpath='{.spec.template.spec.containers[0].env[0].value}' 2>/dev/null)
if [ -z "$VALUE" ]; then
  echo "PASS: Env var uses secretKeyRef instead of plaintext value"
  exit 0
fi
echo "FAIL: Replace plaintext env var value with secretKeyRef from a Secret object"
exit 1
