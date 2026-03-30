#!/bin/bash
echo "🔍 Checking Job status..."
SUCCEEDED=$(kubectl get job data-processor -n k8squest -o jsonpath='{.status.succeeded}' 2>/dev/null)
PARALLELISM=$(kubectl get job data-processor -n k8squest -o jsonpath='{.spec.parallelism}' 2>/dev/null)
if [[ -z "$SUCCEEDED" ]]; then echo "❌ Job not found"; exit 1; fi
if [[ "$PARALLELISM" -ge 1 && "$SUCCEEDED" -ge 5 ]]; then
  echo "✅ Job completed! $SUCCEEDED/5 tasks done, parallelism=$PARALLELISM"
  exit 0
else
  echo "❌ Job status: succeeded=$SUCCEEDED parallelism=$PARALLELISM"
  kubectl get job data-processor -n k8squest
  exit 1
fi
