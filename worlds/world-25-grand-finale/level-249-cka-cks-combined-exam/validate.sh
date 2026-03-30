#!/bin/bash
SCORE=0
# CKA-1
POD=$(kubectl get pod fixed-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
[ "$POD" = "Running" ] && SCORE=$((SCORE+1)) || echo "CKA-1: Pod not Running"
# CKA-2
SS=$(kubectl get statefulset data-store -n k8squest 2>/dev/null | grep data-store)
[ -n "$SS" ] && SCORE=$((SCORE+1)) || echo "CKA-2: StatefulSet missing"
# CKA-3
HPA=$(kubectl get hpa web-hpa -n k8squest 2>/dev/null | grep web-hpa)
[ -n "$HPA" ] && SCORE=$((SCORE+1)) || echo "CKA-3: HPA missing"
# CKA-4
RB=$(kubectl get rolebinding app-sa-binding -n k8squest 2>/dev/null | grep app-sa-binding)
[ -n "$RB" ] && SCORE=$((SCORE+1)) || echo "CKA-4: RoleBinding missing"
# CKS-1
PRIV=$(kubectl get pod hardened-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.privileged}' 2>/dev/null)
[ "$PRIV" != "true" ] && SCORE=$((SCORE+1)) || echo "CKS-1: Pod still privileged"
# CKS-2
PSA=$(kubectl get ns k8squest -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}' 2>/dev/null)
[ -n "$PSA" ] && SCORE=$((SCORE+1)) || echo "CKS-2: No PSA label"
# CKS-3
NP=$(kubectl get networkpolicy default-deny -n k8squest 2>/dev/null | grep default-deny)
[ -n "$NP" ] && SCORE=$((SCORE+1)) || echo "CKS-3: No default-deny NetworkPolicy"
# CKS-4
SC=$(kubectl get pod hardened-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
[ -n "$SC" ] && SCORE=$((SCORE+1)) || echo "CKS-4: No seccomp profile"
echo "Final Score: $SCORE/8 tasks"
[ "$SCORE" -ge 7 ] && echo "PASS: Combined CKA+CKS exam passed!" && exit 0
echo "FAIL: $((8-SCORE)) tasks remaining"; exit 1
