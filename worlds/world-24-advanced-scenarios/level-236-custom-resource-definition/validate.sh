#!/bin/bash
CRD=$(kubectl get crd appconfigs.apps.example.com 2>/dev/null | grep appconfigs)
if [ -n "$CRD" ]; then
  echo "PASS: AppConfig CRD exists"
  exit 0
fi
echo "FAIL: Create CRD appconfigs.apps.example.com"
exit 1
