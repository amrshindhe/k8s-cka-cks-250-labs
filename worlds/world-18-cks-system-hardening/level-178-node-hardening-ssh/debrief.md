## Level 178: Node SSH Hardening

SSH hardening checklist:
1. Restrict SSH source IPs (firewall/iptables)
2. `PermitRootLogin no` in sshd_config
3. `PasswordAuthentication no` (keys only)
4. `MaxAuthTries 3`
5. Use bastion hosts / jump servers
6. Consider replacing SSH with kubectl exec + RBAC
7. Audit SSH access logs regularly