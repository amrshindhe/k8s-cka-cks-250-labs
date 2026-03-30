#!/bin/bash
SCORE=0
# Task 1: not privileged
PRIV=$(kubectl get pod insecure-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.privileged}' 2>/dev/null)
[ "$PRIV" != "true" ] && SCORE=$((SCORE+1)) || echo "Task 1: Still privileged"
# Task 2: check no cluster-admin for app SA
CRB=$(kubectl get clusterrolebinding -o json 2>/dev/null | grep -c "cluster-admin" || echo 0)
[ "${CRB:-1}" -le 3 ] && SCORE=$((SCORE+1)) || echo "Task 2: Too many cluster-admin bindings"
# Task 3: PSA label
PSA=$(kubectl get ns k8squest -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}' 2>/dev/null)
[ -n "$PSA" ] && SCORE=$((SCORE+1)) || echo "Task 3: No PSA enforce label"
# Task 4: seccomp
SC=$(kubectl get pod insecure-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
[ -n "$SC" ] && SCORE=$((SCORE+1)) || echo "Task 4: No seccomp profile"
echo "Score: $SCORE/4 tasks"
[ "$SCORE" -ge 3 ] && echo "PASS: CKS security tasks completed!" && exit 0
echo "FAIL: $((4-SCORE)) tasks remaining"; exit 1
