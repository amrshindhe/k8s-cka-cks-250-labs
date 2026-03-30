#!/bin/bash
DENY=$(kubectl get networkpolicy default-deny-all -n zero-trust-ns 2>/dev/null | grep default-deny-all)
if [ -n "$DENY" ]; then
  echo "PASS: Default-deny NetworkPolicy exists"
  exit 0
fi
echo "FAIL: Create default-deny NetworkPolicy in zero-trust-ns"
exit 1
