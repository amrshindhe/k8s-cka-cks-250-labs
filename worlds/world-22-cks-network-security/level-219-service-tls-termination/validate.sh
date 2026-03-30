#!/bin/bash
PROTO=$(kubectl get ingress secure-ingress -n k8squest -o jsonpath='{.metadata.annotations.nginx\.ingress\.kubernetes\.io/backend-protocol}' 2>/dev/null)
if [ "$PROTO" = "HTTPS" ] || [ "$PROTO" = "GRPCS" ]; then
  echo "PASS: Backend protocol is encrypted: $PROTO"
  exit 0
fi
echo "FAIL: Add backend-protocol: HTTPS annotation for encrypted backend traffic"
exit 1
