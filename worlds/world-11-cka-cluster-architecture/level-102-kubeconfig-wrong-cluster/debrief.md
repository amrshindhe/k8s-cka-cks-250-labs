## Level 102: kubectl Commands Hitting Wrong Cluster

The kubeconfig file (~/.kube/config) stores cluster endpoints, credentials, and contexts. Each context binds a cluster + user + namespace. Wrong server URL means all kubectl calls fail. Always verify with `kubectl config current-context` and `kubectl cluster-info`.