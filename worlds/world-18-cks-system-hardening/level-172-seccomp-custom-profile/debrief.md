## Level 172: Custom Seccomp Profiles

For tighter restrictions, create custom seccomp profiles:
1. Place JSON profile at `/var/lib/kubelet/seccomp/profiles/<name>.json` on ALL nodes
2. Reference in pod: `seccompProfile.type: Localhost, localhostProfile: profiles/<name>.json`

The profile format follows Linux seccomp filter syntax. Start with RuntimeDefault, then refine by removing syscalls the app doesn't need.