#!/bin/bash
REDIRECT=$(kubectl get ingress web-ingress -n k8squest -o jsonpath='{.metadata.annotations.nginx\.ingress\.kubernetes\.io/force-ssl-redirect}' 2>/dev/null)
TLS=$(kubectl get ingress web-ingress -n k8squest -o jsonpath='{.spec.tls}' 2>/dev/null)
if [ "$REDIRECT" = "true" ] || [ -n "$TLS" ]; then
  echo "PASS: Ingress configured for HTTPS"
  exit 0
fi
echo "FAIL: Add force-ssl-redirect annotation and TLS spec"
exit 1
