## Level 176: Falco Runtime Security

Falco detects anomalous behavior at runtime by monitoring:
- syscalls (via eBPF or kernel module)
- Kubernetes audit logs

Key rules to know for CKS:
- Shell spawned in container
- Container running as root
- Write to sensitive files
- Network activity from unexpected processes

Falco config: `/etc/falco/falco.yaml`. Custom rules: `/etc/falco/falco_rules.local.yaml`