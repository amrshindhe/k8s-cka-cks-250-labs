#!/bin/bash
SVC=$(kubectl get ingress web-ingress -n k8squest -o jsonpath='{.spec.rules[0].http.paths[0].backend.service.name}' 2>/dev/null)
if [ "$SVC" = "frontend-svc" ]; then
  echo "PASS: Ingress backend points to correct service"
  exit 0
fi
echo "FAIL: Ingress backend should point to 'frontend-svc', got: $SVC"
exit 1
