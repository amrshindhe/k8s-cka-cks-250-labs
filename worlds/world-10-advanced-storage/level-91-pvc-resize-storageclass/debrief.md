## Level 91: PVC Resize Blocked

Volume expansion requires the StorageClass to explicitly allow it with `allowVolumeExpansion: true`. Without this flag, any attempt to increase PVC size is rejected immediately by the API server.