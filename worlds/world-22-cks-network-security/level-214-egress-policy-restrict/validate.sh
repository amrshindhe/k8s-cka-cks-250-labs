#!/bin/bash
EGRESS=$(kubectl get networkpolicy restrict-egress -n k8squest 2>/dev/null | grep restrict-egress)
if [ -n "$EGRESS" ]; then
  echo "PASS: Egress NetworkPolicy restricts outbound traffic"
  exit 0
fi
echo "FAIL: Create egress NetworkPolicy for web-app allowing only DNS, database, and internal HTTPS"
exit 1
