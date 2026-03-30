#!/bin/bash
LIMIT=$(kubectl get ingress api-ingress -n k8squest -o jsonpath='{.metadata.annotations.nginx\.ingress\.kubernetes\.io/limit-rps}' 2>/dev/null)
if [ -n "$LIMIT" ]; then
  echo "PASS: Rate limiting configured: $LIMIT rps"
  exit 0
fi
echo "FAIL: Add nginx.ingress.kubernetes.io/limit-rps annotation"
exit 1
