## Level 96: Multi-Pod PVC Access Fails

Access modes:
- **ReadWriteOnce (RWO)**: Single node read-write
- **ReadOnlyMany (ROX)**: Multiple nodes read-only
- **ReadWriteMany (RWX)**: Multiple nodes read-write
- **ReadWriteOncePod (RWOP)**: Single pod read-write (K8s 1.22+)

Not all storage backends support RWX. NFS and CephFS support it; most cloud block storage does not.