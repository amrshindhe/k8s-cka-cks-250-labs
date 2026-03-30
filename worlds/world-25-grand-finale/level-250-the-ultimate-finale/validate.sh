#!/bin/bash
echo "╔══════════════════════════════════════╗"
echo "║   K8SQUEST GRAND FINALE VALIDATOR   ║"
echo "╚══════════════════════════════════════╝"
SCORE=0
MAX=10
check() { local msg="$1"; shift; "$@" >/dev/null 2>&1 && { echo "  ✅ $msg"; SCORE=$((SCORE+1)); } || echo "  ❌ $msg"; }
check "Namespace exists" kubectl get namespace masterapp
check "PSA label set" kubectl get ns masterapp -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}' | grep -q baseline
check "NetworkPolicy default-deny" kubectl get networkpolicy default-deny -n masterapp
check "ResourceQuota set" kubectl get resourcequota masterapp-quota -n masterapp
check "Deployment exists" kubectl get deployment webapp -n masterapp
check "HPA configured" kubectl get hpa webapp-hpa -n masterapp
check "Service exists" kubectl get service webapp-svc -n masterapp
check "PVC created" kubectl get pvc db-pvc -n masterapp
check "RBAC RoleBinding" kubectl get rolebinding webapp-binding -n masterapp
check "Non-root pod" kubectl get deployment webapp -n masterapp -o jsonpath='{.spec.template.spec.securityContext.runAsNonRoot}' | grep -q true
echo ""
echo "═══════════════════════════════════════"
echo "  Final Score: $SCORE/$MAX"
if [ "$SCORE" -eq "$MAX" ]; then
  echo ""
  echo "  🏆 PERFECT SCORE! YOU ARE A K8S MASTER!"
  echo "  You completed K8sQuest: 250 levels"
  echo "  From kubectl run to CKA+CKS mastery"
  echo "  The cluster bows to your expertise!"
  exit 0
elif [ "$SCORE" -ge 8 ]; then
  echo "  🌟 EXCELLENT! Almost perfect!"
  exit 0
fi
echo "  Keep going! $((MAX-SCORE)) more to complete"
exit 1
