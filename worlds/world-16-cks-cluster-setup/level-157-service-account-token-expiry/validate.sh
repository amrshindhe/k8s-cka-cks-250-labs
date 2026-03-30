#!/bin/bash
SECRET=$(kubectl get secret app-sa-token -n k8squest 2>/dev/null | grep service-account-token)
if [ -z "$SECRET" ]; then
  echo "PASS: Long-lived SA token secret removed"
  exit 0
fi
echo "FAIL: Delete the service-account-token secret and use projected tokens"
exit 1
