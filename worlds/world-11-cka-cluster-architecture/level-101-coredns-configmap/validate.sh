#!/bin/bash
DNS=$(kubectl get configmap coredns -n kube-system -o jsonpath='{.data.Corefile}' 2>/dev/null | grep forward | awk '{print $3}')
if [ "$DNS" = "8.8.8.8" ]; then
  echo "PASS: CoreDNS using valid upstream DNS 8.8.8.8"
  exit 0
fi
echo "FAIL: CoreDNS forward should point to 8.8.8.8, got: $DNS"
exit 1
