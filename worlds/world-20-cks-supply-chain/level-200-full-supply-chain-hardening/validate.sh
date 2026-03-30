#!/bin/bash
TRIVY=$(which trivy 2>/dev/null)
COSIGN=$(which cosign 2>/dev/null)
KYVERNO=$(kubectl get clusterpolicy supply-chain-policy 2>/dev/null | grep supply-chain)
SCORE=0
[ -n "$TRIVY" ] && SCORE=$((SCORE+1))
[ -n "$COSIGN" ] && SCORE=$((SCORE+1))
[ -n "$KYVERNO" ] && SCORE=$((SCORE+1))
if [ "$SCORE" -ge 2 ]; then
  echo "PASS: Supply chain security tools in place (score: $SCORE/3)"
  exit 0
fi
echo "FAIL: Implement full supply chain: trivy (scan) + cosign (sign) + kyverno (policy)"
exit 1
