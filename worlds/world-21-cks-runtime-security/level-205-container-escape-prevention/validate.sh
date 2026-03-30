#!/bin/bash
PRIV=$(kubectl get pod dangerous-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.privileged}' 2>/dev/null)
HPATH=$(kubectl get pod dangerous-pod -n k8squest -o jsonpath='{.spec.volumes}' 2>/dev/null | grep hostPath)
if [ "$PRIV" != "true" ] && [ -z "$HPATH" ]; then
  echo "PASS: Dangerous hostPath mounts and privileged mode removed"
  exit 0
fi
echo "FAIL: Remove /proc hostPath mount and set privileged: false"
exit 1
