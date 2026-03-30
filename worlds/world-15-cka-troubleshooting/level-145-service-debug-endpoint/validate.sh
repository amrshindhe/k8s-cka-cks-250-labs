#!/bin/bash
EP=$(kubectl get endpoints backend-svc -n k8squest -o jsonpath='{.subsets[0].addresses}' 2>/dev/null)
if [ -n "$EP" ] && [ "$EP" != "null" ]; then
  echo "PASS: Service has endpoints"
  exit 0
fi
echo "FAIL: Service selector doesn't match pod labels. Fix env: prod -> env: staging"
exit 1
