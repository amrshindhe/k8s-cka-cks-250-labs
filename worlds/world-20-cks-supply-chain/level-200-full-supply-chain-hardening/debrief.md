## Level 200: Complete Supply Chain Security

The 4 pillars of container supply chain security:

1. **Scan**: `trivy image` - find CVEs before deployment
2. **Sign**: `cosign sign` - prove image provenance
3. **SBOM**: `syft` - inventory all components
4. **Policy**: Kyverno/OPA - enforce at admission time

Additional:
- Use semantic version tags (never :latest)
- Pin to SHA256 digests in prod
- Private registry with authentication
- Automated updates (Renovate Bot)