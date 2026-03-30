#!/bin/bash
echo "🔍 Checking CronJob schedule..."
SCHEDULE=$(kubectl get cronjob cleanup-job -n k8squest -o jsonpath='{.spec.schedule}' 2>/dev/null)
if [[ -z "$SCHEDULE" ]]; then echo "❌ CronJob not found"; exit 1; fi
FIELDS=$(echo "$SCHEDULE" | wc -w)
if [[ "$FIELDS" -eq 5 ]]; then
  echo "✅ CronJob has valid 5-field schedule: $SCHEDULE"
  exit 0
else
  echo "❌ CronJob schedule has $FIELDS fields (need 5): $SCHEDULE"
  exit 1
fi
