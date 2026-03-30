## Level 140: HostPath Security Risk

HostPath volumes mount host directories directly into pods. Mounting `/` gives full host filesystem access - a critical security vulnerability. Best practices:
- Use specific paths (e.g., `/var/log/containers`)
- Mount readOnly when write access isn't needed
- Prefer alternatives: CSI drivers, emptyDir, ConfigMaps
- Block hostPath with OPA/Gatekeeper or PSA policies