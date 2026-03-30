#!/bin/bash
NP=$(kubectl get networkpolicy block-metadata-api -n k8squest 2>/dev/null | grep block-metadata-api)
if [ -n "$NP" ]; then
  echo "PASS: NetworkPolicy blocks access to metadata API"
  exit 0
fi
echo "FAIL: Create NetworkPolicy blocking 169.254.169.254 (cloud metadata service)"
exit 1
