#!/bin/bash
SUBPATH=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.containers[0].volumeMounts[0].subPath}' 2>/dev/null)
if [ "$SUBPATH" = "nginx.conf" ]; then
  echo "PASS: subPath is set correctly"
  exit 0
fi
echo "FAIL: subPath should be nginx.conf"
exit 1
