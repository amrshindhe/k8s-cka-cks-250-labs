#!/bin/bash
# Check etcd is running
ETCD=$(kubectl get pod -n kube-system -l component=etcd --no-headers 2>/dev/null | grep Running | head -1)
if [ -n "$ETCD" ]; then
  echo "PASS: etcd is running (restore succeeded or not needed)"
  exit 0
fi
echo "FAIL: etcd restore requires node-level access. Follow the restore procedure."
exit 1
