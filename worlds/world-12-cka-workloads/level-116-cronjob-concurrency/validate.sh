#!/bin/bash
POLICY=$(kubectl get cronjob report-generator -n k8squest -o jsonpath='{.spec.concurrencyPolicy}' 2>/dev/null)
if [ "$POLICY" = "Forbid" ]; then
  echo "PASS: CronJob concurrencyPolicy is Forbid"
  exit 0
fi
echo "FAIL: CronJob should have concurrencyPolicy: Forbid"
exit 1
