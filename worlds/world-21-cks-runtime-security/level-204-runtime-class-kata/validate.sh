#!/bin/bash
RC=$(kubectl get pod tenant-b-app -n tenant-b -o jsonpath='{.spec.runtimeClassName}' 2>/dev/null)
if [ "$RC" = "kata-containers" ] || [ "$RC" = "gvisor" ]; then
  echo "PASS: Pod uses sandboxed runtime for tenant isolation: $RC"
  exit 0
fi
echo "FAIL: Add runtimeClassName: kata-containers for tenant workload isolation"
exit 1
