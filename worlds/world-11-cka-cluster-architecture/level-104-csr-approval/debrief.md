## Level 104: Certificate Signing Request Pending

In Kubernetes, user certificates are issued through the CSR API:
1. User generates private key + CSR
2. CSR is submitted as a CertificateSigningRequest object
3. Cluster admin approves with `kubectl certificate approve`
4. User extracts the signed cert from `.status.certificate`

This is the standard way to create client certificates for users.