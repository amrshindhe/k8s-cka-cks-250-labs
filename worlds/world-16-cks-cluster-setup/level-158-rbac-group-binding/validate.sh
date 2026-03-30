#!/bin/bash
GROUP=$(kubectl get rolebinding dev-team-binding -n development -o jsonpath='{.subjects[0].name}' 2>/dev/null)
if [ "$GROUP" = "dev-team" ]; then
  echo "PASS: RoleBinding references correct group 'dev-team'"
  exit 0
fi
echo "FAIL: Fix group name from 'dev-team-typo' to 'dev-team'"
exit 1
