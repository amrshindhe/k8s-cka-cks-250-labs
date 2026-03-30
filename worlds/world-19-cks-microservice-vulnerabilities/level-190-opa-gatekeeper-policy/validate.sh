#!/bin/bash
CT=$(kubectl get constrainttemplate requireresourcelimits 2>/dev/null | grep requireresourcelimits)
if [ -n "$CT" ]; then
  echo "PASS: OPA Gatekeeper ConstraintTemplate exists"
  exit 0
fi
echo "FAIL: OPA Gatekeeper needed for policy enforcement"
exit 1
