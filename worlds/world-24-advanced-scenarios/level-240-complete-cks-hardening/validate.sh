#!/bin/bash
SCORE=0
# Check anonymous auth
ANON=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep anonymous-auth | grep false)
[ -n "$ANON" ] && SCORE=$((SCORE+1)) || echo "Missing: anonymous-auth=false"
# Check audit
AUDIT=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '
' | grep audit-log-path)
[ -n "$AUDIT" ] && SCORE=$((SCORE+1)) || echo "Missing: audit logging"
# Check Falco
FALCO=$(kubectl get pod -A -l app=falco --no-headers 2>/dev/null | head -1)
[ -n "$FALCO" ] && SCORE=$((SCORE+1)) || echo "Missing: Falco"
echo "CKS hardening score: $SCORE/3 (core checks)"
[ "$SCORE" -ge 2 ] && echo "PASS: Core CKS controls applied" && exit 0
echo "FAIL: Apply full CKS hardening checklist"; exit 1
