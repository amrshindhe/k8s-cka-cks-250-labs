#!/bin/bash
NP=$(kubectl get networkpolicy quarantine -n k8squest 2>/dev/null | grep quarantine)
if [ -n "$NP" ]; then
  echo "PASS: Quarantine NetworkPolicy exists for incident response"
  exit 0
fi
echo "FAIL: Create quarantine NetworkPolicy for incident response"
exit 1
