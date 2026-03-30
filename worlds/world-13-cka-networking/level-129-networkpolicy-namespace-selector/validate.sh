#!/bin/bash
NS_SEL=$(kubectl get networkpolicy allow-monitoring -n k8squest -o yaml 2>/dev/null | grep -c "namespaceSelector")
if [ "$NS_SEL" -gt 0 ]; then
  echo "PASS: NetworkPolicy includes namespaceSelector"
  exit 0
fi
echo "FAIL: Add namespaceSelector to allow Prometheus from monitoring namespace"
exit 1
