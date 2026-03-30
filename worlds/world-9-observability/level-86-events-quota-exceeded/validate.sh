#!/bin/bash
echo "Checking quota and deployment..."
READY=$(kubectl get deploy scaled-app -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
QUOTA=$(kubectl get resourcequota pod-quota -n k8squest -o jsonpath='{.spec.hard.pods}' 2>/dev/null)
if [[ "$READY" -ge 5 ]]; then
  echo "✅ Deployment has $READY/5 pods ready. Quota allows $QUOTA pods."
  exit 0
else
  echo "❌ Only $READY/5 pods ready. Check quota: pods hard=$QUOTA"
  kubectl get events -n k8squest --sort-by='.lastTimestamp' | tail -5
  exit 1
fi
