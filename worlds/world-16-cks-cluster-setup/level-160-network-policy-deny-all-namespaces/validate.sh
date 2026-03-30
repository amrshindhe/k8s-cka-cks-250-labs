#!/bin/bash
NP=$(kubectl get networkpolicy default-deny-all -n tenant-a 2>/dev/null | grep default-deny-all)
if [ -n "$NP" ]; then
  echo "PASS: Default-deny NetworkPolicy exists for tenant-a"
  exit 0
fi
echo "FAIL: Create default-deny NetworkPolicy in tenant-a namespace"
exit 1
