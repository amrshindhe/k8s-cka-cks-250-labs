#!/bin/bash
echo "Checking ResourceQuota and Deployment..."
READY=$(kubectl get deploy quota-test -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
QUOTA_CPU=$(kubectl get resourcequota compute-quota -n k8squest -o jsonpath='{.spec.hard.requests\.cpu}' 2>/dev/null)
if [[ "$READY" -ge 3 ]]; then
  echo "✅ All 3 pods running! Quota CPU=$QUOTA_CPU"
  exit 0
else
  echo "❌ Only $READY/3 pods ready. Quota may be too small."
  kubectl describe resourcequota compute-quota -n k8squest
  exit 1
fi
