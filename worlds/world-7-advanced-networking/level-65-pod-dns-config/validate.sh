#!/bin/bash
echo "🔍 Checking pod DNS config..."
PHASE=$(kubectl get pod custom-dns-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
DNS=$(kubectl get pod custom-dns-pod -n k8squest -o jsonpath='{.spec.dnsPolicy}' 2>/dev/null)
NS=$(kubectl get pod custom-dns-pod -n k8squest -o jsonpath='{.spec.dnsConfig.nameservers[0]}' 2>/dev/null)
if [[ -z "$PHASE" ]]; then echo "❌ Pod not found"; exit 1; fi
if [[ "$DNS" != "None" || ("$DNS" == "None" && "$NS" != "1.2.3.4") ]]; then
  echo "✅ DNS config fixed: policy=$DNS, nameserver=$NS, phase=$PHASE"
  exit 0
else
  echo "❌ Pod still using bad DNS: policy=$DNS, nameserver=$NS"
  exit 1
fi
