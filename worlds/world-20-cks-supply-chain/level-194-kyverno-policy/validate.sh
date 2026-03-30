#!/bin/bash
CP=$(kubectl get clusterpolicy require-trusted-registry 2>/dev/null | grep require-trusted-registry)
if [ -n "$CP" ]; then
  echo "PASS: Kyverno ClusterPolicy enforces image registry"
  exit 0
fi
echo "FAIL: Install Kyverno and create ClusterPolicy for trusted registry enforcement"
exit 1
