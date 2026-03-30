## Level 127: External Traffic Policy

- **Cluster** (default): Traffic may be routed to pods on any node (extra hop). Source IP is SNAT'd to node IP.
- **Local**: Traffic only goes to pods on the receiving node. Source IP is preserved. But if no local pod exists, connection is dropped.

Use `Local` when source IP matters (logging, rate limiting, geo-blocking).