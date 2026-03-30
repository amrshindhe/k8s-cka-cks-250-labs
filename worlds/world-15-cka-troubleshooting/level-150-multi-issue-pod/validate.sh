#!/bin/bash
IMG=$(kubectl get pod complex-app -n k8squest -o jsonpath='{.spec.containers[0].image}' 2>/dev/null)
CPU=$(kubectl get pod complex-app -n k8squest -o jsonpath='{.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
ENV=$(kubectl get pod complex-app -n k8squest -o jsonpath='{.spec.containers[0].env[0].name}' 2>/dev/null)
ISSUES=0
[ "$IMG" = "nginx:1.25" ] || { echo "Issue: Image should be nginx:1.25"; ISSUES=$((ISSUES+1)); }
[ "$CPU" = "100m" ] || { echo "Issue: CPU request should be 100m"; ISSUES=$((ISSUES+1)); }
[ "$ENV" = "APP_ENV" ] || { echo "Issue: Missing APP_ENV environment variable"; ISSUES=$((ISSUES+1)); }
if [ "$ISSUES" -eq 0 ]; then echo "PASS: All 3 issues fixed!"; exit 0; fi
echo "FAIL: $ISSUES issues remaining"; exit 1
