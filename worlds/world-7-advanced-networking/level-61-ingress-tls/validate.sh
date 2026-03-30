#!/bin/bash
echo "🔍 Checking Ingress TLS configuration..."
SECRET=$(kubectl get ingress web-ingress -n k8squest -o jsonpath='{.spec.tls[0].secretName}' 2>/dev/null)
if [[ -z "$SECRET" ]]; then echo "❌ Ingress not found"; exit 1; fi
EXISTS=$(kubectl get secret "$SECRET" -n k8squest -o jsonpath='{.type}' 2>/dev/null)
if [[ "$EXISTS" == "kubernetes.io/tls" ]]; then
  echo "✅ Ingress TLS secret '$SECRET' exists and is type kubernetes.io/tls"
  exit 0
else
  echo "❌ TLS secret '$SECRET' not found or wrong type: $EXISTS"
  exit 1
fi
