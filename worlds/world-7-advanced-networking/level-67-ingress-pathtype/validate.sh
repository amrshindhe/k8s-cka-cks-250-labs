#!/bin/bash
echo "🔍 Checking Ingress pathType..."
PT=$(kubectl get ingress api-ingress -n k8squest -o jsonpath='{.spec.rules[0].http.paths[0].pathType}' 2>/dev/null)
if [[ -z "$PT" ]]; then echo "❌ Ingress not found"; exit 1; fi
if [[ "$PT" == "Prefix" ]]; then
  echo "✅ Ingress pathType=Prefix — routes all paths under /api"
  exit 0
else
  echo "❌ Ingress pathType=$PT (should be Prefix)"
  exit 1
fi
