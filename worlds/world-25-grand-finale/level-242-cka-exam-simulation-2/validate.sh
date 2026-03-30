#!/bin/bash
SCORE=0
# Fix 1
IMG=$(kubectl get pod broken-pod -n k8squest -o jsonpath='{.spec.containers[0].image}' 2>/dev/null)
[ "$IMG" = "nginx:1.25" ] && SCORE=$((SCORE+1)) || echo "Fix 1: Pod image typo: $IMG"
# Fix 2
EP=$(kubectl get endpoints broken-svc -n k8squest -o jsonpath='{.subsets}' 2>/dev/null)
[ -n "$EP" ] && SCORE=$((SCORE+1)) || echo "Fix 2: Service has no endpoints"
# Fix 3
RESOURCE=$(kubectl get role broken-role -n k8squest -o jsonpath='{.rules[0].resources[0]}' 2>/dev/null)
[ "$RESOURCE" = "pods" ] && SCORE=$((SCORE+1)) || echo "Fix 3: Resource should be 'pods' not '$RESOURCE'"
echo "Score: $SCORE/3 fixes"
[ "$SCORE" -eq 3 ] && echo "PASS: All 3 issues fixed!" && exit 0
echo "FAIL: $((3-SCORE)) issues remaining"; exit 1
