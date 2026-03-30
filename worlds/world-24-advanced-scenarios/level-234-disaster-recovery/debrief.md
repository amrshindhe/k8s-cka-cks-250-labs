## Level 234: etcd Disaster Recovery

Restore order MATTERS:
1. Stop kube-apiserver (prevents writes during restore)
2. Stop etcd
3. `etcdctl snapshot restore` with correct flags
4. Update etcd manifest data-dir
5. Restart etcd
6. Restart kube-apiserver

Verify backup first: `etcdctl snapshot status BACKUP`. The `--initial-cluster-token` should differ from the original to prevent split-brain.