## Level 95: App Cannot Write to Mounted Volume

`fsGroup` is a pod-level security context that sets the group ownership of mounted volumes. When set, Kubernetes chowns the volume to the specified GID. The running user (runAsUser) must be part of this group to write. This is different from `runAsGroup` which sets the primary group of the process.