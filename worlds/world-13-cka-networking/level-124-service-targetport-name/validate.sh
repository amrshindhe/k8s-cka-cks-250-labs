#!/bin/bash
TP=$(kubectl get service api-svc -n k8squest -o jsonpath='{.spec.ports[0].targetPort}' 2>/dev/null)
if [ "$TP" = "http" ]; then
  echo "PASS: Service targetPort matches container port name 'http'"
  exit 0
fi
echo "FAIL: Service targetPort 'http-api' doesn't match container port name 'http'"
exit 1
