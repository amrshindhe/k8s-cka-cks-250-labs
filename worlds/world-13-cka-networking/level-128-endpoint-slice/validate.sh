#!/bin/bash
EP=$(kubectl get endpoints app-svc -n k8squest -o jsonpath='{.subsets}' 2>/dev/null)
if [ -n "$EP" ] && [ "$EP" != "null" ]; then
  echo "PASS: Service has endpoints"
  exit 0
fi
echo "FAIL: Service has no endpoints - selector doesn't match pod labels"
exit 1
