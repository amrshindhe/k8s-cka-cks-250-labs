#!/bin/bash
RULE=$(grep -l "shadow\|sensitive" /etc/falco/falco_rules.local.yaml 2>/dev/null)
if [ -n "$RULE" ]; then
  echo "PASS: Sensitive file access detection rule exists"
  exit 0
fi
echo "FAIL: Add sensitive file read detection rule to falco_rules.local.yaml"
exit 1
