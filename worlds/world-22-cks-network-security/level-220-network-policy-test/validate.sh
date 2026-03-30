#!/bin/bash
NP=$(kubectl get networkpolicy allow-only-frontend -n k8squest 2>/dev/null | grep allow-only-frontend)
if [ -n "$NP" ]; then
  echo "PASS: NetworkPolicy exists. Run test pods to verify enforcement."
  echo "  Allowed: kubectl run test --image=busybox --labels=app=frontend -n k8squest -- wget backend-svc:8080"
  echo "  Blocked: kubectl run test2 --image=busybox -n k8squest -- wget backend-svc:8080 (should fail)"
  exit 0
fi
echo "FAIL: NetworkPolicy allow-only-frontend not found"
exit 1
