#!/bin/bash
DEFAULTS=$(kubectl get storageclass -o jsonpath='{range .items[*]}{.metadata.annotations.storageclass\.kubernetes\.io/is-default-class}{"
"}{end}' 2>/dev/null | grep -c "true")
if [ "$DEFAULTS" -eq 1 ]; then
  echo "PASS: Exactly one default StorageClass"
  exit 0
fi
echo "FAIL: Should have exactly one default StorageClass, found: $DEFAULTS"
exit 1
