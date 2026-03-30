#!/bin/bash
APE=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.allowPrivilegeEscalation}' 2>/dev/null)
RNR=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.runAsNonRoot}' 2>/dev/null)
SECCOMP=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
ISSUES=0
[ "$APE" = "false" ] || { echo "Need: allowPrivilegeEscalation: false"; ISSUES=$((ISSUES+1)); }
[ "$RNR" = "true" ] || { echo "Need: runAsNonRoot: true"; ISSUES=$((ISSUES+1)); }
[ -n "$SECCOMP" ] || { echo "Need: seccompProfile"; ISSUES=$((ISSUES+1)); }
if [ "$ISSUES" -eq 0 ]; then echo "PASS: All restricted PSA requirements met"; exit 0; fi
echo "FAIL: $ISSUES PSA restricted requirements missing"; exit 1
