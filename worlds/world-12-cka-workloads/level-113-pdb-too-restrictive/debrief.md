## Level 113: PDB Too Restrictive

A PDB with `minAvailable: 100%` means zero pods can be disrupted voluntarily. This blocks:
- Rolling updates (need to terminate old pods)
- Node drain operations
- Cluster upgrades

Best practice: Set minAvailable to N-1 or 80-90% to maintain availability while allowing disruptions.