#!/bin/bash
NS_A=$(kubectl get namespace team-a 2>/dev/null | grep team-a)
NS_B=$(kubectl get namespace team-b 2>/dev/null | grep team-b)
if [ -n "$NS_A" ] && [ -n "$NS_B" ]; then
  echo "PASS: Separate namespaces for team-a and team-b"
  exit 0
fi
echo "FAIL: Create separate namespaces team-a and team-b with ResourceQuota and RBAC"
exit 1
