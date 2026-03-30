#!/bin/bash
VERSION=$(kubectl version --short 2>/dev/null | grep Server | awk '{print $3}')
if echo "$VERSION" | grep -q "v1.28\|v1.29\|v1.30"; then
  echo "PASS: Cluster is on version $VERSION"
  exit 0
fi
echo "FAIL: Upgrade cluster to v1.28 following kubeadm upgrade procedure"
exit 1
