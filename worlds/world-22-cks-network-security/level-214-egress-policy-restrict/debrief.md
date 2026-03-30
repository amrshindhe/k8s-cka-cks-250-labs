## Level 214: Egress Restriction

Egress NetworkPolicy controls where pods can make outgoing connections. For data exfiltration prevention:
1. Block all egress by default
2. Allow DNS (required for name resolution)
3. Allow specific database/service connections
4. Allow internal CIDRs for intra-cluster traffic
5. Block all public internet (or allow specific domains)

Note: NetworkPolicy IP blocks use CIDR, not DNS names.