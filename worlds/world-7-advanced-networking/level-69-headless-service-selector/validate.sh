#!/bin/bash
echo "🔍 Checking headless service endpoints..."
SELECTOR=$(kubectl get svc mysql-headless -n k8squest -o jsonpath='{.spec.selector.app}' 2>/dev/null)
ENDPOINTS=$(kubectl get endpoints mysql-headless -n k8squest -o jsonpath='{.subsets}' 2>/dev/null)
if [[ -z "$SELECTOR" ]]; then echo "❌ Service not found"; exit 1; fi
if [[ "$SELECTOR" == "mysql" && -n "$ENDPOINTS" ]]; then
  echo "✅ Headless service selector=app:$SELECTOR, endpoints found!"
  exit 0
else
  echo "❌ selector=app:$SELECTOR, endpoints='$ENDPOINTS'"
  kubectl get endpoints mysql-headless -n k8squest
  exit 1
fi
