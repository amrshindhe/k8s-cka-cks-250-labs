## Level 154: TLS Version Enforcement

TLS 1.0 and 1.1 have known vulnerabilities (POODLE, BEAST). Kubernetes supports:
- `VersionTLS10`, `VersionTLS11` (deprecated)
- `VersionTLS12` (minimum recommended)
- `VersionTLS13` (strongest)

Set on kube-apiserver, kubelet, etcd. Also configure `--tls-cipher-suites` to exclude weak ciphers.