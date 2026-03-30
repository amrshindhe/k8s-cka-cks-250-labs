#!/bin/bash
POLICY=$(kubectl get mutatingwebhookconfiguration pod-mutation-webhook -o jsonpath='{.webhooks[0].failurePolicy}' 2>/dev/null)
if [ "$POLICY" = "Ignore" ] || [ "$POLICY" = "Fail" ]; then
  echo "PASS: Webhook configuration exists with failurePolicy: $POLICY"
  exit 0
fi
echo "FAIL: Fix webhook certificate or set failurePolicy: Ignore as temporary measure"
exit 1
