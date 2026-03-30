## Level 136: StorageClass Reclaim Policy

StorageClass `reclaimPolicy` sets the default for dynamically provisioned PVs:
- **Delete**: PV and underlying storage deleted when PVC is deleted (default)
- **Retain**: PV and storage kept, PV goes to Released state

For production, use Retain. The PV must be manually cleaned up and re-provisioned after release.