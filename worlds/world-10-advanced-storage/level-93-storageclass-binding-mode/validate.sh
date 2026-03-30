#!/bin/bash
MODE=$(kubectl get storageclass zone-aware-sc -o jsonpath='{.volumeBindingMode}' 2>/dev/null)
if [ "$MODE" = "WaitForFirstConsumer" ]; then
  echo "PASS: volumeBindingMode is WaitForFirstConsumer"
  exit 0
fi
echo "FAIL: volumeBindingMode should be WaitForFirstConsumer, got: $MODE"
exit 1
