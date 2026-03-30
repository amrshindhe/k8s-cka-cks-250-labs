#!/bin/bash
PRIV=$(kubectl get pod network-tool -n k8squest -o jsonpath='{.spec.containers[0].securityContext.privileged}' 2>/dev/null)
if [ "$PRIV" != "true" ]; then
  echo "PASS: Container is not privileged"
  exit 0
fi
echo "FAIL: Remove privileged: true and use specific capabilities instead"
exit 1
