## Level 182: Microservice Network Policies

In microservices architecture, each service should only accept traffic from its direct callers. Use NetworkPolicy to enforce this:
- frontend: allow ingress from ingress controller
- backend: allow ingress from frontend only
- database: allow ingress from backend only

This limits blast radius if one service is compromised.