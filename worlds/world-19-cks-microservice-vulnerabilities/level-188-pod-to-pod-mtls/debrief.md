## Level 188: mTLS Between Services

mTLS (mutual TLS) encrypts and authenticates service-to-service communication:
- Both sides present certificates
- Traffic is encrypted in transit
- Services can verify each other's identity

Options:
1. **Istio**: Install service mesh, add `istio-injection: enabled` label, create PeerAuthentication
2. **Linkerd**: Simpler setup, automatic mTLS
3. **Manual**: Configure TLS in each application

For CKS: understand concepts, know Istio basics.