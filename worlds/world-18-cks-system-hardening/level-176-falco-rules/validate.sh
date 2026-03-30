#!/bin/bash
FALCO=$(systemctl is-active falco 2>/dev/null)
if [ "$FALCO" = "active" ]; then
  echo "PASS: Falco is running"
  exit 0
fi
FALCO_POD=$(kubectl get pod -A -l app=falco --no-headers 2>/dev/null | head -1)
if [ -n "$FALCO_POD" ]; then
  echo "PASS: Falco is running as a pod"
  exit 0
fi
echo "FAIL: Install Falco and add shell detection rule"
exit 1
