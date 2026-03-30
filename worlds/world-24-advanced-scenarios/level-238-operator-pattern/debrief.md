## Level 238: Kubernetes Operators

Operator = CRD + Custom Controller
- CRD defines desired state
- Controller reconciles actual state to desired
- Automates: provisioning, scaling, backup, failover, upgrades

Well-known operators:
- **CloudNativePG**: PostgreSQL
- **Strimzi**: Kafka
- **Prometheus Operator**: Monitoring stack
- **cert-manager**: TLS certificates

OperatorHub.io has 250+ production operators.