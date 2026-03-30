## Level 205: Container Escape Prevention

Common container escape techniques:
- **Privileged mode**: Nearly full host access
- **/proc mount**: Can read host processes, modify namespaces
- **hostPath /**: Full host filesystem
- **SYS_PTRACE**: Debug host processes
- **CAP_SYS_ADMIN**: Various admin operations

Defense: PSA restricted level + RuntimeDefault seccomp + AppArmor blocks most escapes.