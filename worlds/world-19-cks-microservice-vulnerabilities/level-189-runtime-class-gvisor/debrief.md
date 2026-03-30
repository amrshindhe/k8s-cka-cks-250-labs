## Level 189: Container Runtime Sandboxing

Sandboxed runtimes add isolation layer:
- **gVisor (runsc)**: User-space kernel in Go. Intercepts syscalls without hitting host kernel. Lower performance but high isolation.
- **Kata Containers**: Lightweight VMs with dedicated kernel. Strong isolation, near-VM security.

RuntimeClass selects the runtime per-pod. Requires the runtime installed on nodes. For CKS: know how to create RuntimeClass and reference it.