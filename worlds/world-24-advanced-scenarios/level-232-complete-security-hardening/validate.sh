#!/bin/bash
SCORE=0
# PSA label
PSA=$(kubectl get ns secure-app -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}' 2>/dev/null)
[ -n "$PSA" ] && SCORE=$((SCORE+1)) || echo "Missing: PSA enforce label"
# NetworkPolicy
NP=$(kubectl get networkpolicy default-deny -n secure-app 2>/dev/null | grep default-deny)
[ -n "$NP" ] && SCORE=$((SCORE+1)) || echo "Missing: default-deny NetworkPolicy"
# ResourceQuota
RQ=$(kubectl get resourcequota secure-quota -n secure-app 2>/dev/null | grep secure-quota)
[ -n "$RQ" ] && SCORE=$((SCORE+1)) || echo "Missing: ResourceQuota"
# Non-root
RNR=$(kubectl get deployment webapp -n secure-app -o jsonpath='{.spec.template.spec.securityContext.runAsNonRoot}' 2>/dev/null)
[ "$RNR" = "true" ] && SCORE=$((SCORE+1)) || echo "Missing: runAsNonRoot"
# Resources set
CPU=$(kubectl get deployment webapp -n secure-app -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
[ -n "$CPU" ] && SCORE=$((SCORE+1)) || echo "Missing: resource requests"
echo "Security score: $SCORE/5"
[ "$SCORE" -ge 4 ] && echo "PASS: Namespace is secured" && exit 0
echo "FAIL: $((5-SCORE)) security controls still missing"; exit 1
