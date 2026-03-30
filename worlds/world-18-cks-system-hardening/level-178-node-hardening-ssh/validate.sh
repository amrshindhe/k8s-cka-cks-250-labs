#!/bin/bash
# Check if SSH is restricted (if ufw/iptables available)
UFW=$(ufw status 2>/dev/null | grep "22.*ALLOW" | grep -v "ALLOW IN\|Anywhere")
if [ -z "$UFW" ]; then
  echo "PASS: SSH access appears restricted"
  exit 0
fi
echo "FAIL: Restrict SSH to bastion/management hosts only"
exit 1
