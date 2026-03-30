## Level 132: Default StorageClass

Only one StorageClass should have `is-default-class: 'true'`. If multiple are default, PVC creation without explicit storageClassName fails. To fix: `kubectl patch storageclass fast-ssd -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"false"}}}'`