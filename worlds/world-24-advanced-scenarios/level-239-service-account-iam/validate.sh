#!/bin/bash
SA_ANNOT=$(kubectl get sa app-sa -n k8squest -o jsonpath='{.metadata.annotations}' 2>/dev/null)
if echo "$SA_ANNOT" | grep -q "role-arn\|workload-identity"; then
  echo "PASS: ServiceAccount has cloud identity annotation"
  exit 0
fi
echo "FAIL: Annotate ServiceAccount with cloud IAM role (IRSA/Workload Identity)"
exit 1
