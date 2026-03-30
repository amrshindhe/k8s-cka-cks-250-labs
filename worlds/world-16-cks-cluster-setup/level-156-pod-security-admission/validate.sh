#!/bin/bash
ENFORCE=$(kubectl get namespace production -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}' 2>/dev/null)
if [ -n "$ENFORCE" ]; then
  echo "PASS: Namespace has PSA enforce label: $ENFORCE"
  exit 0
fi
echo "FAIL: Add pod-security.kubernetes.io/enforce label to production namespace"
exit 1
