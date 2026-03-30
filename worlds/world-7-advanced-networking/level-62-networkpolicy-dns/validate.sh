#!/bin/bash
echo "🔍 Checking NetworkPolicy for DNS egress..."
NP=$(kubectl get networkpolicy restrict-egress -n k8squest -o jsonpath='{.spec.egress}' 2>/dev/null)
if [[ -z "$NP" ]]; then echo "❌ NetworkPolicy not found"; exit 1; fi
if echo "$NP" | grep -q "53"; then
  echo "✅ NetworkPolicy allows DNS (port 53)!"
  exit 0
else
  echo "❌ NetworkPolicy does NOT allow DNS port 53"
  echo "Current egress rules: $NP"
  exit 1
fi
