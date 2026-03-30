## Level 152: etcd Encryption at Rest

EncryptionConfiguration encrypts resources in etcd. Providers (in order):
- **aescbc**: AES-CBC with 32-byte key (strong)
- **aesgcm**: AES-GCM (faster, key rotation recommended)
- **identity**: No encryption (plaintext, always last for reads)

After enabling, existing secrets aren't encrypted until re-written: `kubectl get secrets -A -o json | kubectl replace -f -`