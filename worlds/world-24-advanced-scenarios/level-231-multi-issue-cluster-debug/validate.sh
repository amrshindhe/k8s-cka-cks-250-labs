#!/bin/bash
ISSUES=0
# Check RBAC
VERBS=$(kubectl get role pod-manager -n k8squest -o jsonpath='{.rules[0].verbs}' 2>/dev/null | grep -c "create")
[ "$VERBS" -gt 0 ] || { echo "Issue 1: RBAC missing create verb"; ISSUES=$((ISSUES+1)); }
# Check probe port
PROBE=$(kubectl get pod api-pod -n k8squest -o jsonpath='{.spec.containers[0].readinessProbe.httpGet.port}' 2>/dev/null)
[ "$PROBE" != "9999" ] || { echo "Issue 2: Probe still on wrong port 9999"; ISSUES=$((ISSUES+1)); }
# Check DNS egress
DNS=$(kubectl get networkpolicy strict-egress -n k8squest -o yaml 2>/dev/null | grep -c "port: 53")
[ "$DNS" -gt 0 ] || { echo "Issue 3: DNS not allowed in NetworkPolicy"; ISSUES=$((ISSUES+1)); }
# Check quota
PODS=$(kubectl get resourcequota ns-quota -n k8squest -o jsonpath='{.spec.hard.pods}' 2>/dev/null)
[ "${PODS:-2}" -gt 2 ] || { echo "Issue 4: Pod quota too low"; ISSUES=$((ISSUES+1)); }
# Check image
IMG=$(kubectl get deployment web -n k8squest -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null)
echo "$IMG" | grep -q "doesnotexist" && { echo "Issue 5: Bad image tag"; ISSUES=$((ISSUES+1)); }
if [ "$ISSUES" -eq 0 ]; then echo "PASS: All 5 issues fixed!"; exit 0; fi
echo "FAIL: $ISSUES issues remaining"; exit 1
