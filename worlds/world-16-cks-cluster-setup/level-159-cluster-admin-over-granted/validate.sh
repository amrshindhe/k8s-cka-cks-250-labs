#!/bin/bash
CRB=$(kubectl get clusterrolebinding app-sa-admin -o jsonpath='{.roleRef.name}' 2>/dev/null)
if [ "$CRB" = "cluster-admin" ]; then
  echo "FAIL: app-sa has cluster-admin! Remove this and use minimal Role"
  exit 1
fi
echo "PASS: cluster-admin ClusterRoleBinding removed"
exit 0
