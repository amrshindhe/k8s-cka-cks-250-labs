#!/bin/bash
SC=$(kubectl get storageclass standard-sc -o jsonpath='{.allowVolumeExpansion}' 2>/dev/null)
if [ "$SC" = "true" ]; then
  echo "PASS: StorageClass allows volume expansion"
  exit 0
fi
echo "FAIL: StorageClass missing allowVolumeExpansion: true"
exit 1
