#!/bin/bash
METRICS=$(kubectl top nodes 2>/dev/null | grep -v NAME | head -1)
if [ -n "$METRICS" ]; then
  echo "PASS: metrics-server is working"
  exit 0
fi
echo "FAIL: metrics-server not available. Install it to enable HPA."
exit 1
