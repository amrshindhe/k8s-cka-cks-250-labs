#!/bin/bash
echo "🔍 Checking NetworkPolicy cross-namespace rules..."
NP=$(kubectl get networkpolicy allow-internal -n k8squest -o jsonpath='{.spec.ingress}' 2>/dev/null)
if [[ -z "$NP" ]]; then echo "❌ NetworkPolicy not found"; exit 1; fi
if echo "$NP" | grep -q "namespaceSelector\|monitoring"; then
  echo "✅ NetworkPolicy includes namespaceSelector for cross-namespace access!"
  exit 0
else
  echo "❌ NetworkPolicy missing namespaceSelector"
  kubectl get networkpolicy allow-internal -n k8squest -o yaml
  exit 1
fi
