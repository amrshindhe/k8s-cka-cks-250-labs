## Level 192: Software Bill of Materials (SBOM)

SBOM is an inventory of all software components in a container image. Formats:
- **SPDX**: Linux Foundation standard
- **CycloneDX**: OWASP standard

Tools:
- **Syft**: Generate SBOMs
- **Grype**: Scan SBOMs for CVEs
- **Cosign**: Sign and attach SBOMs to images

Required for software supply chain security compliance (Executive Order 14028).