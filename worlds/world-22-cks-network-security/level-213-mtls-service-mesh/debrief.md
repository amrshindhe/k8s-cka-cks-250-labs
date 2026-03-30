## Level 213: Istio mTLS Modes

- **DISABLE**: No mTLS, plaintext only
- **PERMISSIVE**: Accepts both mTLS and plaintext (migration mode)
- **STRICT**: mTLS required, rejects plaintext

For CKS: STRICT mode ensures all traffic is encrypted and mutually authenticated. PERMISSIVE is for gradual migration only. Set STRICT at namespace or mesh level.