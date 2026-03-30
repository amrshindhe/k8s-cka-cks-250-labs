#!/bin/bash
DS=$(kubectl get daemonset kube-proxy -n kube-system -o jsonpath='{.status.desiredNumberScheduled}' 2>/dev/null)
if [ -n "$DS" ] && [ "$DS" -gt 0 ]; then
  echo "PASS: kube-proxy DaemonSet is running"
  exit 0
fi
echo "FAIL: kube-proxy DaemonSet not found in kube-system"
exit 1
