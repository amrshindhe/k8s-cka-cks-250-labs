## Level 232: Complete Namespace Security Hardening

Full CKS checklist:
- [ ] PSA enforce: restricted label on namespace
- [ ] Default-deny NetworkPolicy + DNS allow
- [ ] ResourceQuota limits
- [ ] LimitRange defaults
- [ ] RBAC: least-privilege roles
- [ ] Pod securityContext: runAsNonRoot, seccomp
- [ ] Container securityContext: no privilege escalation, readOnly FS, drop ALL caps
- [ ] Specific image versions
- [ ] Resource requests and limits
- [ ] Health probes