## Level 208: PSP to PSA Migration

PodSecurityPolicy was removed in K8s 1.25. Migration path:
1. Add PSA labels to namespace in `warn` mode first
2. Fix pod violations shown in warnings
3. Switch to `enforce` mode
4. Remove PSP objects and RBAC

PSA levels map to PSP roughly:
- PSP `privileged: false` ≈ PSA `baseline`
- PSP `MustRunAsNonRoot` + no privesc ≈ PSA `restricted`