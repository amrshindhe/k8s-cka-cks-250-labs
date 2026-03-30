## Level 105: etcd Backup Command

etcd uses mTLS. The backup command needs:
```bash
ETCDCTL_API=3 etcdctl snapshot save /backup/snapshot.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key
```
The cert paths are found in the etcd pod spec (`/etc/kubernetes/pki/etcd/`).