#!/bin/bash
AA=$(kubectl get pod web-pod -n k8squest -o jsonpath='{.metadata.annotations.container\.apparmor\.security\.beta\.kubernetes\.io/web}' 2>/dev/null)
if [ "$AA" = "runtime/default" ] || [ "$AA" = "localhost/custom-profile" ]; then
  echo "PASS: AppArmor profile is applied: $AA"
  exit 0
fi
echo "FAIL: Add AppArmor annotation: container.apparmor.security.beta.kubernetes.io/web: runtime/default"
exit 1
