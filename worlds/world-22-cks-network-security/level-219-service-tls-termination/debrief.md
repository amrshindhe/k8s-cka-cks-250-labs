## Level 219: End-to-End TLS

TLS termination at ingress means backend traffic is unencrypted. For end-to-end encryption:
1. `backend-protocol: HTTPS`: Forward HTTPS to backend
2. `ssl-passthrough: true`: Pass TLS directly, ingress doesn't decrypt
3. Service mesh mTLS: Encrypt between all pods automatically

For PCI-DSS, HIPAA: often requires end-to-end encryption, not just edge TLS.