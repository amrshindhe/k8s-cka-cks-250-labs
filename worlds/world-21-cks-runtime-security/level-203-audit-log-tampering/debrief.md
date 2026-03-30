## Level 203: Audit Log Integrity

Audit logs must be protected from tampering:
1. **Remote forwarding**: Ship logs to external SIEM immediately
2. **Immutable storage**: Write to WORM storage or log management service
3. **Log signing**: Sign audit records (advanced)
4. **Separate cluster**: Dedicated logging cluster inaccessible from target

For CKS: know audit webhook configuration for external forwarding.