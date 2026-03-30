## Level 164: Host Namespace Sharing

Pod spec flags that share host namespaces (all dangerous):
- `hostPID: true`: Container sees all host processes (can signal them)
- `hostNetwork: true`: Container uses host network stack
- `hostIPC: true`: Container accesses host IPC (shared memory)

The baseline PSA standard blocks all three. Only allow with explicit justification.