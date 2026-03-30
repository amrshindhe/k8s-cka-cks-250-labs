## Level 181: PSA Restricted Requirements

Restricted PSA requires:
1. `spec.securityContext.seccompProfile.type: RuntimeDefault` or Localhost
2. `spec.securityContext.runAsNonRoot: true`
3. `containers.securityContext.allowPrivilegeEscalation: false`
4. `containers.securityContext.capabilities.drop: [ALL]`
5. No hostPID, hostIPC, hostNetwork
6. No privileged containers
7. No hostPath volumes