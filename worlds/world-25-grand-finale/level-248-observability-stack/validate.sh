#!/bin/bash
PROM=$(kubectl get deployment -n monitoring -l app.kubernetes.io/name=prometheus --no-headers 2>/dev/null | head -1)
GRAFANA=$(kubectl get deployment -n monitoring -l app.kubernetes.io/name=grafana --no-headers 2>/dev/null | head -1)
if [ -n "$PROM" ] || [ -n "$GRAFANA" ]; then
  echo "PASS: Observability stack is deployed"
  exit 0
fi
echo "FAIL: Deploy kube-prometheus-stack: helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring"
exit 1
