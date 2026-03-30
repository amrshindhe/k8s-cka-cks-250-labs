#!/bin/bash
VS=$(kubectl get volumesnapshot data-snapshot -n k8squest -o jsonpath='{.status.readyToUse}' 2>/dev/null)
if [ "$VS" = "true" ]; then
  echo "PASS: VolumeSnapshot is ready"
  exit 0
fi
# In exam, validate the YAML structure
VS_EXISTS=$(kubectl get volumesnapshot data-snapshot -n k8squest 2>/dev/null | grep data-snapshot)
if [ -n "$VS_EXISTS" ]; then
  echo "PASS: VolumeSnapshot created (CSI driver availability may vary)"
  exit 0
fi
echo "FAIL: Create VolumeSnapshot 'data-snapshot' for PVC 'important-data'"
exit 1
