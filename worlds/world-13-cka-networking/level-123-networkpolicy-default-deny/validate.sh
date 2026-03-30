#!/bin/bash
POLICIES=$(kubectl get networkpolicy -n k8squest --no-headers 2>/dev/null | wc -l)
ALLOW=$(kubectl get networkpolicy -n k8squest -o yaml 2>/dev/null | grep -c "ingress:" || echo 0)
if [ "$POLICIES" -gt 1 ] && [ "$ALLOW" -gt 0 ]; then
  echo "PASS: Allow NetworkPolicy added alongside default-deny"
  exit 0
fi
echo "FAIL: Need an allow NetworkPolicy for web-app ingress on port 80"
exit 1
