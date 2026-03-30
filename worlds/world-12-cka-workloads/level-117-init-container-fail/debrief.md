## Level 117: Init Container Failures

Init containers run sequentially before app containers. They must ALL exit with code 0 for the main containers to start. If an init container fails, Kubernetes restarts it according to the pod's restartPolicy. The pod stays in `Init:0/1` (or similar) status until all inits succeed.