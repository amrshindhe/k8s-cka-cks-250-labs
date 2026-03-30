## Level 191: Image Vulnerability Scanning

Trivy scans container images:
```bash
trivy image nginx:1.21
trivy image --severity CRITICAL,HIGH nginx:1.21
trivy image --ignore-unfixed nginx:1.21
```

Integrate scanning in CI/CD:
- Block deployments with CRITICAL CVEs
- Auto-update base images weekly
- Use distroless/scratch bases for minimal attack surface

For CKS: know trivy CLI commands.