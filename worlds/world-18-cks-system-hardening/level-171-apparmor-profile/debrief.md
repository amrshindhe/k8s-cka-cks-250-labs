## Level 171: AppArmor in Kubernetes

AppArmor limits per-program capabilities. In Kubernetes, apply via pod annotations:
```
container.apparmor.security.beta.kubernetes.io/<container-name>: <profile>
```
Profile values:
- `runtime/default`: Container runtime's default profile
- `localhost/<profile-name>`: Custom profile loaded on node
- `unconfined`: No AppArmor (insecure)

In K8s 1.30+, AppArmor moved to securityContext.appArmorProfile.