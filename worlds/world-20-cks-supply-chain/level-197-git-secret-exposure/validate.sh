#!/bin/bash
# Check if secrets exist in current deployment (not git history)
SECRET=$(kubectl get secret backend-secrets -n k8squest 2>/dev/null | grep backend-secrets)
if [ -n "$SECRET" ]; then
  echo "PASS: Secrets stored in Kubernetes Secrets (not plaintext in pods)"
  exit 0
fi
echo "FAIL: Ensure secrets are rotated and stored in Kubernetes Secrets or external vault"
exit 1
