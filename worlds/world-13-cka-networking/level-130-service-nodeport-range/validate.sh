#!/bin/bash
NP=$(kubectl get service app-service -n k8squest -o jsonpath='{.spec.ports[0].nodePort}' 2>/dev/null)
if [ -n "$NP" ] && [ "$NP" -ge 30000 ] && [ "$NP" -le 32767 ]; then
  echo "PASS: NodePort $NP is in valid range (30000-32767)"
  exit 0
fi
echo "FAIL: NodePort should be between 30000-32767, got: $NP"
exit 1
