## Level 155: NodeRestriction Plugin

NodeRestriction limits what kubelets can do:
- Can only modify their own Node object
- Can only modify pods bound to their node
- Cannot add privileged labels (e.g., `node-restriction.kubernetes.io/*`)
- Cannot create/modify other nodes

This prevents a compromised node from affecting the rest of the cluster.