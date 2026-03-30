## Level 156: Pod Security Admission

PSA replaced PodSecurityPolicy in K8s 1.25+. Labels control enforcement per namespace:
- `enforce`: Reject violating pods
- `audit`: Log violations (allow)
- `warn`: Warn but allow

Security levels:
- **privileged**: No restrictions
- **baseline**: Moderate restrictions (blocks privileged, hostPID, dangerous caps)
- **restricted**: Strict (non-root, no privilege escalation, seccompProfile required)