## Level 169: Seccomp Profiles

Seccomp (secure computing mode) restricts which syscalls a process can make. Options:
- **Unconfined**: All syscalls allowed (insecure)
- **RuntimeDefault**: Container runtime's default profile (~300 syscalls allowed)
- **Localhost**: Custom profile from node filesystem

RuntimeDefault blocks dangerous syscalls like ptrace, mount, unshare. Required by 'restricted' PSA. CKS exam focuses on configuring this.