#!/bin/bash
KIND=$(kubectl get clusterrolebinding node-reader-binding -o jsonpath='{.kind}' 2>/dev/null)
if [ "$KIND" = "ClusterRoleBinding" ]; then
  echo "PASS: ClusterRoleBinding exists for cluster-wide node access"
  exit 0
fi
echo "FAIL: Need ClusterRoleBinding (not RoleBinding) for cluster-scoped resources"
exit 1
