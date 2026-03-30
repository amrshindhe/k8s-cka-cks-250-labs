#!/bin/bash
SCORE=0
# Check cluster-admin removed
CRB=$(kubectl get clusterrolebinding app-sa-cluster-admin -o jsonpath='{.roleRef.name}' 2>/dev/null)
[ "$CRB" != "cluster-admin" ] && SCORE=$((SCORE+1)) || echo "Fix 1: Remove cluster-admin binding"
# Check wildcard removed
WC=$(kubectl get role wildcard-role -n k8squest -o jsonpath='{.rules[0].verbs[0]}' 2>/dev/null)
[ "$WC" != "*" ] && SCORE=$((SCORE+1)) || echo "Fix 2: Remove wildcard verbs"
# Check broad binding removed
BROAD=$(kubectl get clusterrolebinding all-users-view-all 2>/dev/null | grep all-users)
[ -z "$BROAD" ] && SCORE=$((SCORE+1)) || echo "Fix 3: Remove all-users ClusterRoleBinding"
echo "Fixed: $SCORE/3 RBAC violations"
[ "$SCORE" -eq 3 ] && echo "PASS: All RBAC violations remediated" && exit 0
echo "FAIL: $((3-SCORE)) violations remaining"; exit 1
