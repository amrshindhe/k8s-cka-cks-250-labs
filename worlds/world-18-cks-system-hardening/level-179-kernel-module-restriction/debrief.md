## Level 179: Dangerous Linux Capabilities

Critical capabilities to NEVER grant:
- **SYS_MODULE**: Load/unload kernel modules (full kernel access)
- **SYS_ADMIN**: Catch-all admin capability (almost root)
- **SYS_PTRACE**: Debug/trace processes
- **NET_ADMIN**: Network configuration (can intercept traffic)
- **DAC_READ_SEARCH**: Bypass file permission checks

These capabilities effectively give container escape abilities.