## Level 130: NodePort Valid Range

NodePort services must use ports in the range **30000-32767** (configurable via `--service-node-port-range` on kube-apiserver, default 30000-32767). This range is reserved for Kubernetes services to avoid conflicts with well-known system ports. Common mistake: accidentally using the application port (8080) as the NodePort.