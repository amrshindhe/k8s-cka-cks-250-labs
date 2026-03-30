## Level 100: Storage Capacity Quota Exceeded

ResourceQuota can limit total storage consumption per namespace. When a PVC would exceed the quota, it's rejected at creation time. Options: increase quota, reduce PVC size, or delete other PVCs to free capacity.