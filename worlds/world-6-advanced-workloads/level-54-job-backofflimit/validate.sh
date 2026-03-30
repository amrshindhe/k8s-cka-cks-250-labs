#!/bin/bash
echo "🔍 Checking migration job..."
SUCCEEDED=$(kubectl get job migration-job -n k8squest -o jsonpath='{.status.succeeded}' 2>/dev/null)
BACKOFF=$(kubectl get job migration-job -n k8squest -o jsonpath='{.spec.backoffLimit}' 2>/dev/null)
if [[ -z "$SUCCEEDED" ]]; then echo "❌ Job not found"; exit 1; fi
if [[ "$BACKOFF" -ge 1 && "$SUCCEEDED" -ge 1 ]]; then
  echo "✅ Migration completed! backoffLimit=$BACKOFF succeeded=$SUCCEEDED"
  exit 0
else
  echo "❌ job succeeded=$SUCCEEDED backoffLimit=$BACKOFF"
  kubectl describe job migration-job -n k8squest | tail -20
  exit 1
fi
