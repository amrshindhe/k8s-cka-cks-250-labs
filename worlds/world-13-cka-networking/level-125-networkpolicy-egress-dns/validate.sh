#!/bin/bash
DNS_ALLOWED=$(kubectl get networkpolicy strict-egress -n k8squest -o yaml 2>/dev/null | grep -c "port: 53")
if [ "$DNS_ALLOWED" -gt 0 ]; then
  echo "PASS: DNS port 53 is allowed in egress policy"
  exit 0
fi
echo "FAIL: Add egress rule for port 53 (UDP/TCP) to allow DNS resolution"
exit 1
