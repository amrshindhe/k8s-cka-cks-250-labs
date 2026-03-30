#!/bin/bash
echo "🔍 Checking ExternalName service..."
EXTNAME=$(kubectl get svc database -n k8squest -o jsonpath='{.spec.externalName}' 2>/dev/null)
TYPE=$(kubectl get svc database -n k8squest -o jsonpath='{.spec.type}' 2>/dev/null)
if [[ -z "$EXTNAME" ]]; then echo "❌ Service not found"; exit 1; fi
if [[ "$TYPE" == "ExternalName" && "$EXTNAME" != *"wrong"* ]]; then
  echo "✅ ExternalName service points to: $EXTNAME"
  exit 0
else
  echo "❌ ExternalName=$EXTNAME Type=$TYPE"
  exit 1
fi
