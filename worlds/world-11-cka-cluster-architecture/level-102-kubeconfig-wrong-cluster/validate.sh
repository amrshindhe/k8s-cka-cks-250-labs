#!/bin/bash
SERVER=$(kubectl config view --raw -o jsonpath='{.clusters[0].cluster.server}' 2>/dev/null)
if echo "$SERVER" | grep -q "127.0.0.1\|localhost"; then
  echo "PASS: kubeconfig points to local cluster"
  exit 0
fi
echo "FAIL: Server URL should point to valid cluster (127.0.0.1:6443)"
exit 1
