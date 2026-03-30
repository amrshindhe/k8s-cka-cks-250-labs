#!/bin/bash
SECRET=$(kubectl get secret tls-secret -n k8squest -o jsonpath='{.type}' 2>/dev/null)
if [ "$SECRET" = "kubernetes.io/tls" ]; then
  echo "PASS: TLS secret exists in k8squest namespace"
  exit 0
fi
echo "FAIL: Create TLS secret 'tls-secret' of type kubernetes.io/tls in k8squest namespace"
exit 1
