#!/bin/bash
PROVISIONER=$(kubectl get storageclass local-sc -o jsonpath='{.provisioner}' 2>/dev/null)
if [ "$PROVISIONER" = "kubernetes.io/no-provisioner" ]; then
  echo "PASS: Using available local storage provisioner"
  exit 0
fi
echo "FAIL: CSI driver ebs.csi.aws.com not available in this environment"
exit 1
