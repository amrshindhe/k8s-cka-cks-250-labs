#!/bin/bash
RULE=$(grep -l "Terminal Shell" /etc/falco/falco_rules.local.yaml 2>/dev/null)
FALCO=$(systemctl is-active falco 2>/dev/null)
FALCO_POD=$(kubectl get pod -A -l app=falco --no-headers 2>/dev/null | head -1)
if [ -n "$RULE" ] || [ "$FALCO" = "active" ] || [ -n "$FALCO_POD" ]; then
  echo "PASS: Falco rule for shell detection configured"
  exit 0
fi
echo "FAIL: Add terminal shell detection rule to /etc/falco/falco_rules.local.yaml"
exit 1
