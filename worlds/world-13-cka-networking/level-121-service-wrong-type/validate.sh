#!/bin/bash
TYPE=$(kubectl get service web-service -n k8squest -o jsonpath='{.spec.type}' 2>/dev/null)
if [ "$TYPE" = "NodePort" ] || [ "$TYPE" = "LoadBalancer" ]; then
  echo "PASS: Service type $TYPE allows external access"
  exit 0
fi
echo "FAIL: Service type should be NodePort or LoadBalancer for external access"
exit 1
