#!/bin/bash
# Check if Istio or Linkerd is available
ISTIO=$(kubectl get namespace istio-system 2>/dev/null | grep istio-system)
LINKERD=$(kubectl get namespace linkerd 2>/dev/null | grep linkerd)
if [ -n "$ISTIO" ] || [ -n "$LINKERD" ]; then
  echo "PASS: Service mesh is installed for mTLS"
  exit 0
fi
echo "FAIL: Service mesh (Istio/Linkerd) needed for automatic mTLS between pods"
exit 1
