#!/bin/bash
echo "🔍 Checking IngressClass..."
CLASS=$(kubectl get ingress my-ingress -n k8squest -o jsonpath='{.spec.ingressClassName}' 2>/dev/null)
if [[ -z "$CLASS" ]]; then echo "❌ Ingress not found"; exit 1; fi
if [[ "$CLASS" != *"wrong"* ]]; then
  echo "✅ Ingress uses class: $CLASS"
  exit 0
else
  echo "❌ Ingress uses non-existent class: $CLASS"
  echo "Available classes: $(kubectl get ingressclass 2>/dev/null || echo 'none')"
  exit 1
fi
