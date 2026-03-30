#!/bin/bash
DNS=$(kubectl get configmap coredns -n kube-system -o jsonpath='{.data.Corefile}' 2>/dev/null | grep forward | awk '{print $3}')
TAINT=$(kubectl get nodes -o jsonpath='{range .items[*]}{.spec.taints[*].key}{"
"}{end}' 2>/dev/null | grep maintenance | wc -l)
SCORE=0
[ "$DNS" = "8.8.8.8" ] && SCORE=$((SCORE+1))
[ "$TAINT" -eq 0 ] && SCORE=$((SCORE+1))
if [ "$SCORE" -ge 2 ]; then
  echo "PASS: Major incidents resolved (DNS fixed, no maintenance taints)"
  exit 0
fi
echo "FAIL: Fix all issues: DNS ($DNS), maintenance taints ($TAINT)"
exit 1
