#!/bin/bash
ISTIO=$(kubectl get namespace istio-system 2>/dev/null | grep istio-system)
PA=$(kubectl get peerauthentication -n k8squest 2>/dev/null | grep default)
if [ -n "$ISTIO" ] && [ -n "$PA" ]; then
  echo "PASS: Istio installed with PeerAuthentication"
  exit 0
fi
if [ -n "$ISTIO" ]; then
  echo "PASS: Istio is installed"
  exit 0
fi
echo "FAIL: Install Istio: istioctl install --set profile=default"
exit 1
