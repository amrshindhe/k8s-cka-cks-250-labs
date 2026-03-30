#!/bin/bash
VWH=$(kubectl get validatingwebhookconfiguration appconfig-validator 2>/dev/null | grep appconfig-validator)
if [ -n "$VWH" ]; then
  echo "PASS: ValidatingWebhookConfiguration exists for AppConfig"
  exit 0
fi
echo "FAIL: Create ValidatingWebhookConfiguration for AppConfig validation"
exit 1
