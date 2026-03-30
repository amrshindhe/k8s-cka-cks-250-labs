## Level 174: Safe vs Unsafe Sysctls

Safe (namespace-scoped) sysctls - allowed by default:
- `net.core.somaxconn`
- `net.ipv4.tcp_syncookies`
- `net.ipv4.ping_group_range`

Unsafe (node-level) sysctls - need explicit allowlisting:
- `kernel.msgmax`, `kernel.sem`, `kernel.shmmax`
- `net.core.netdev_max_backlog`

Allowlist on kubelet: `--allowed-unsafe-sysctls=net.core.somaxconn`