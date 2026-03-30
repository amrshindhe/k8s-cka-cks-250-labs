#!/bin/bash
echo "🔍 Checking Service port names..."
PORTS=$(kubectl get svc web-service -n k8squest -o jsonpath='{.spec.ports}' 2>/dev/null)
if [[ -z "$PORTS" ]]; then echo "❌ Service not found"; exit 1; fi
P1=$(kubectl get svc web-service -n k8squest -o jsonpath='{.spec.ports[0].name}' 2>/dev/null)
P2=$(kubectl get svc web-service -n k8squest -o jsonpath='{.spec.ports[1].name}' 2>/dev/null)
if [[ -n "$P1" && -n "$P2" ]]; then
  echo "✅ Service ports have names: port[0]=$P1, port[1]=$P2"
  exit 0
else
  echo "❌ Service ports missing names: port[0]='$P1' port[1]='$P2'"
  exit 1
fi
