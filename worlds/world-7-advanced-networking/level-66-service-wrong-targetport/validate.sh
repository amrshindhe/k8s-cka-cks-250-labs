#!/bin/bash
echo "🔍 Checking Service targetPort..."
TARGET=$(kubectl get svc nginx-service -n k8squest -o jsonpath='{.spec.ports[0].targetPort}' 2>/dev/null)
if [[ -z "$TARGET" ]]; then echo "❌ Service not found"; exit 1; fi
if [[ "$TARGET" == "80" ]]; then
  echo "✅ Service targetPort=80 matches nginx container port"
  exit 0
else
  echo "❌ Service targetPort=$TARGET but nginx listens on 80"
  exit 1
fi
