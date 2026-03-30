#!/bin/bash
SCORE=0
# Task 1
NP=$(kubectl get networkpolicy deny-restricted-ingress -n k8squest 2>/dev/null | grep deny)
[ -n "$NP" ] && SCORE=$((SCORE+1)) || echo "Task 1 incomplete: NetworkPolicy"
# Task 2
PV=$(kubectl get pv exam-pv 2>/dev/null | grep exam-pv)
[ -n "$PV" ] && SCORE=$((SCORE+1)) || echo "Task 2 incomplete: PV"
# Task 3
DEPLOY=$(kubectl get deployment exam-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null | grep nginx)
[ -n "$DEPLOY" ] && SCORE=$((SCORE+1)) || echo "Task 3 incomplete: Deployment"
# Task 4
SVC=$(kubectl get service exam-app -n k8squest 2>/dev/null | grep exam-app)
[ -n "$SVC" ] && SCORE=$((SCORE+1)) || echo "Task 4 incomplete: Service"
# Task 5
REPLICAS=$(kubectl get deployment exam-app -n k8squest -o jsonpath='{.spec.replicas}' 2>/dev/null)
[ "$REPLICAS" = "5" ] && SCORE=$((SCORE+1)) || echo "Task 5 incomplete: Scale to 5"
echo "Score: $SCORE/5 tasks"
[ "$SCORE" -eq 5 ] && echo "PASS: All CKA tasks completed!" && exit 0
echo "FAIL: Complete all 5 tasks"; exit 1
