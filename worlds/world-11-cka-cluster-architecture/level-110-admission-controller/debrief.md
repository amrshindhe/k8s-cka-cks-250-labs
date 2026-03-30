## Level 110: Admission Controllers

Admission controllers intercept API requests after authentication/authorization. LimitRanger applies default resource limits from LimitRange objects. Without it, pods bypass limit enforcement. Key admission controllers for CKA:
- **NodeRestriction**: Limits kubelet API access
- **LimitRanger**: Enforces LimitRange defaults
- **ResourceQuota**: Enforces ResourceQuota limits
- **PodSecurity**: Enforces Pod Security Standards