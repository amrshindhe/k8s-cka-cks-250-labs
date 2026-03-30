## Level 158: RBAC Group Binding

RBAC subjects can be users, groups, or service accounts. Groups come from the authentication layer (e.g., OIDC group claims, x509 certificate Organization field). Group names are case-sensitive. A typo in the group name means no members of that group get access - silent failure that's hard to diagnose without checking `kubectl auth can-i`.