#!/bin/bash
HP=$(kubectl get pod log-reader -n k8squest -o jsonpath='{.spec.volumes[0].hostPath.path}' 2>/dev/null)
if [ "$HP" = "/var/log/containers" ]; then
  echo "PASS: hostPath is restricted to /var/log/containers"
  exit 0
fi
echo "FAIL: hostPath '/' is dangerous. Restrict to /var/log/containers"
exit 1
