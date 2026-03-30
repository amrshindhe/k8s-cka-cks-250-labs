## Level 168: Privilege Escalation

`allowPrivilegeEscalation: false` sets the `no_new_privs` flag on the process. This prevents:
- setuid/setgid binaries from gaining elevated privileges
- sudo/su from working
- Exploiting SUID vulnerabilities

Required by the 'restricted' PSA level. Always set to false unless the app explicitly needs privilege escalation.