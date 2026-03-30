#!/bin/bash
PRIV=$(kubectl get pod insecure-runtime-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.privileged}' 2>/dev/null)
APE=$(kubectl get pod insecure-runtime-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.allowPrivilegeEscalation}' 2>/dev/null)
SECCOMP=$(kubectl get pod insecure-runtime-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
ISSUES=0
[ "$PRIV" != "true" ] || { echo "Issue: privileged must be false"; ISSUES=$((ISSUES+1)); }
[ "$APE" = "false" ] || { echo "Issue: allowPrivilegeEscalation must be false"; ISSUES=$((ISSUES+1)); }
[ -n "$SECCOMP" ] || { echo "Issue: seccompProfile required"; ISSUES=$((ISSUES+1)); }
if [ "$ISSUES" -eq 0 ]; then echo "PASS: All runtime security controls applied"; exit 0; fi
echo "FAIL: $ISSUES runtime security issues remaining"; exit 1
