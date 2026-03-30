#!/bin/bash
AA=$(kubectl get pod -n k8squest -o jsonpath='{.items[0].metadata.annotations}' 2>/dev/null | grep apparmor)
if [ -n "$AA" ]; then
  echo "PASS: AppArmor profile is applied to container"
  exit 0
fi
echo "FAIL: Verify AppArmor profile denies writes to /etc"
exit 1
